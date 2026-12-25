import re
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_iwd as M


def itm(efeitos=(), textos=(1, 2, 3, -1)):
    d = bytearray(0x72 + 56)
    d[:8] = b"ITM V1  "
    struct.pack_into("<ii", d, 8, *textos[:2])
    struct.pack_into("<ii", d, 0x50, *textos[2:])
    struct.pack_into("<IHI", d, 0x64, 0x72, 1, len(d))
    for op, p1, especial in efeitos:
        e = bytearray(48)
        struct.pack_into("<HBBi", e, 0, op, 1, 0, p1)
        struct.pack_into("<i", e, 44, especial)
        d += e
    return bytes(d)


def are(baus):
    """ARE minima so com baus: [(x, y, [itens])]"""
    d = bytearray(0x11C)
    d[:8] = b"AREAV1.0"
    itens, tab = b"", b""
    for x, y, v in baus:
        b = bytearray(192)
        struct.pack_into("<HH", b, 0x20, x, y)
        struct.pack_into("<II", b, 0x40, len(itens) // 20, len(v))
        tab += b
        itens += b"".join(i.encode().ljust(20, b"\0") for i in v)
    struct.pack_into("<IHHI", d, 0x70, len(d), len(baus), len(itens) // 20, len(d) + len(tab))
    return bytes(d) + tab + itens


class LeitorFalso:
    def __init__(self, arqs):
        self.a = arqs

    def ler(self, n, e):
        return self.a.get((n, e), b"")


def original():
    a = {(i, "itm"): itm() for i in M.ITENS}
    a.update({x: b"x" for x in M.EXTRAS})
    linhas = "\n".join(f"{v.upper()} Plat02 abc abc * *" for v in M.LINHAS.values())
    a["rndtres", "2da"] = f"2DA V1.0\n*\n 1 2 3 4 5\n{linhas}\n".encode()
    return a


class Testes(unittest.TestCase):
    def test_textos_que_mudam_de_numero(self):
        d = itm([(139, 77, 0), (7, 55, 0), (319, 11, 1080), (139, 0, 0)])
        fx = 0x72 + 56
        self.assertEqual(M.textos_do_item(d), [(8, 1), (12, 2), (0x50, 3), (fx + 4, 77), (fx + 96 + 44, 1080)])

    def test_linha_guarda_repeticao_e_troca_o_plat02(self):
        plano = M.planejar(LeitorFalso(original()))
        self.assertEqual(plano["linhas"]["TG4TRES"], ["zplat02z", "abc", "abc"])

    def test_original_incompleto_para(self):
        a = original()
        del a[M.ITENS[0], "itm"]
        with self.assertRaises(SystemExit):
            M.planejar(LeitorFalso(a))

    def test_bau_certo_e_nao_o_vizinho(self):
        d = are([(1, 2, ["aaa"]), (5, 6, ["bbb", "ccc"]), (9, 9, [])])
        self.assertEqual(M.bau(d, 5, 6), ["bbb", "ccc"])
        self.assertEqual(M.bau(d, 1, 2), ["aaa"])
        self.assertEqual(M.bau(d, 7, 7), [])
        self.assertIn("container_to_add_to = uv_qual + 1", M.FUNCOES)  # a contagem do WeiDU comeca em 1

    def test_tp2_e_tra_batem(self):
        plano = M.planejar(LeitorFalso(original()))
        t = M.tp2(plano)
        falas = [(b"", x) for x in ("zero", "um", "dois ~ til", "Flecha de de Alta")]
        with tempfile.TemporaryDirectory() as p:
            for l in ("en_US", "pt_BR"):
                (Path(p) / "lang" / l).mkdir(parents=True)
                ent, txt = b"", b""
                for som, f in falas:
                    ent += struct.pack("<H8sIIII", 3, som, 0, 0, len(txt), len(f.encode()))
                    txt += f.encode()
                (Path(p) / "lang" / l / "dialog.tlk").write_bytes(b"TLK V1  \0\0" + struct.pack("<II", 4, 18 + len(ent)) + ent + txt)
            tra = M.tra(plano, Path(p), "pt_BR")
        self.assertIn("Flecha de Alta", tra)
        self.assertEqual(set(re.findall(r"SAY \w+ @(\d+)", t)), set(re.findall(r"^@(\d+)", tra, re.M)) - {"1"})
        for l in M.LINHAS:
            linha = re.search(rf"^APPEND ~rndtres.2da~ ~({l} .*)~$", t, re.M)[1].split()
            self.assertEqual(len(linha), 41)


if __name__ == "__main__":
    unittest.main()
