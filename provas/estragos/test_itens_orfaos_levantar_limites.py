import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_orfaos as io_


def itm(nome):
    d = bytearray(0x72)
    d[:8] = b"ITM V1  "
    struct.pack_into("<ii", d, 8, 1, 1)
    struct.pack_into("<H", d, 0x1C, 0x14)
    struct.pack_into("<I", d, 0x60, 0)
    struct.pack_into("<IH", d, 0x18, 0, 0x01)
    ref = nome.encode().ljust(8, b"\0")
    d[0x20:0x28] = ref
    return bytes(d)


def are_com_itens(nomes):
    d = bytearray(0x11C)
    d[:8] = b"AREAV1.0"
    q = len(nomes)
    struct.pack_into("<HI", d, 0x76, q, 0x11C)
    struct.pack_into("<I", d, 0x78, 0x11C)
    for k, nm in enumerate(nomes):
        ref = nm.encode().ljust(8, b"\0")
        d[0x78 + 20 * k:0x78 + 20 * k + 8] = ref
    return bytes(d)


def dlg_com_item(item_name):
    return f'0 0 0 "" "{item_name}" "" AC\n'.encode()


def cre_com_item(item_name, pode_cair=True):
    d = bytearray(0x300)
    d[:8] = b"CRE V1.0"
    o = 0x2E0  # after header
    q = 1
    struct.pack_into("<II", d, 0x2BC, o, q)
    flags = 0 if pode_cair else 8
    ref = item_name.encode().ljust(8, b"\0")
    d[o:o+8] = ref
    struct.pack_into("<I", d, o + 0x10, flags)
    return bytes(d)


class Falso:
    def __init__(self, arq, tlk):
        self.arq, self.tlk = arq, tlk

    def nomes(self, ext):
        return sorted(n[:-4] for n in self.arq if n.endswith("." + ext))

    def ler(self, nome, ext):
        return self.arq[f"{nome}.{ext}"]

    def txt(self, i):
        return self.tlk[i] if 0 <= i < len(self.tlk) else ""


def classificados(arq, tlk):
    v = {n: c for c, n, *_ in io_.classificar(Falso(arq, tlk))}
    return v


class TestEstrangos(unittest.TestCase):
    def test_estrago1_linha89_concatenacao_dlg(self):
        """Linha 89: 'dlg:' + n (certo) vs 'dlg:' - n (estrago: TypeError)."""
        tlk = ["Chao", "x"] + [""] * 10
        arq = {
            "fala.dlg": dlg_com_item("x"),
            "x.itm": itm("x"),
        }
        tem, presos, procurados = io_.levantar(Falso(arq, tlk))
        self.assertIn("x", procurados, "x deve estar em procurados (citado em dlg)")

    def test_estrago2_linha101_offset_q_are(self):
        """Linha 101: q lido em 0x76 (certo) vs 119 (estrago: q=0, itens do chao perdidos).
        Com q certo, itens do chao entram em tem -> nao sao orfas.
        Com q=119 fixo, loop processa demais/menos."""
        tlk = ["Chao"] * 2
        arq = {
            "zona.are": are_com_itens(["a", "b", "c"]),
            "a.itm": itm("a"),
            "b.itm": itm("b"),
            "c.itm": itm("c"),
        }
        v = classificados(arq, tlk)
        self.assertEqual(v, {"a": "OCULTO", "b": "OCULTO", "c": "OCULTO"}, "com q lido certo, a, b e c estao no chao, nao sao orfas")

    def test_estrago3_linha103_fatiamento_are(self):
        """Linha 103: fatiamento certo d[o+20k:o+20k+8] vs errado d[o+20k:o+20+k+8].
        Com fatiamento certo, todos itens do chao entram em tem."""
        tlk = ["Chao"] * 2
        arq = {
            "zona.are": are_com_itens(["a", "b", "c"]),
            "a.itm": itm("a"),
            "b.itm": itm("b"),
            "c.itm": itm("c"),
        }
        v = classificados(arq, tlk)
        self.assertEqual(v, {"a": "OCULTO", "b": "OCULTO", "c": "OCULTO"}, "com fatiamento certo, a, b e c estao no chao")

    def test_estrago4_linha106_and_versus_or_cre(self):
        """Linha 106: 'and' (certo: so processa CRE citado) vs 'or' (estrago: processa todo CRE V1.0).
        CRE nao citado nao deve ser processado com 'and' -> item vira OCULTO."""
        tlk = ["Chao"] * 2
        arq = {
            "monstro.cre": cre_com_item("x", pode_cair=True),
            "x.itm": itm("x"),
        }
        v = classificados(arq, tlk)
        self.assertIn("x", v, "cre nao citado: item deve ser OCULTO com 'and'")
        self.assertEqual(v["x"], "OCULTO")


if __name__ == "__main__":
    unittest.main()
