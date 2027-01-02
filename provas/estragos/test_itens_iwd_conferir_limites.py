import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_iwd as M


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


def cre(itens=(), hp=7):
    """CRE minima so com inventario: [(item, qtd1, qtd2, qtd3, lugar)]"""
    d = bytearray(0x2E0)
    d[:8] = b"CRE V1.0"
    o = len(d)
    for item, q1, q2, q3, lugar in itens:
        e = bytearray(20)
        e[:8] = item.encode().ljust(8, b"\0")
        struct.pack_into("<III", e, 8, q1, q2, q3)
        e[12] = {"INV": 0, "WEAPON1": 1, "WEAPON2": 2, "WEAPON3": 3, "WEAPON4": 4}.get(lugar, 0)
        d += e
    struct.pack_into("<II", d, 0x2BC, o, len(itens))
    struct.pack_into("<H", d, 0x26, hp)
    return bytes(d)


def dialog_tlk():
    """TLK minimo com 0 entradas."""
    return b"TLK V1  \0\0" + struct.pack("<II", 0, 18)


class LeitorFalso:
    def __init__(self, arqs):
        self.a = arqs

    def ler(self, n, e):
        v = self.a.get((n, e))
        if v is not None:
            return v
        if e == "are":
            return are([])
        if e == "cre":
            return cre()
        return b""

    def nomes(self, ext):
        return sorted({n for (n, e) in self.a if e == ext})

    def txt(self, i):
        return ""


def rndtres_2da(linhas):
    """rndtres.2da com as linhas dadas: {nome: [itens]}"""
    corpo = "\n".join(f"{nome.upper()} {' '.join(itens)} * *" for nome, itens in linhas.items())
    return f"2DA V1.0\n*\n 1 2 3 4 5\n{corpo}\n".encode("latin-1")


class TestConferirEstragos(unittest.TestCase):
    """Testes que pegam estragos na funcao conferir, chamando-a de verdade."""

    def _setup_jogo(self, arqs_extra):
        """Cria um diretorio de jogo falso com dialog.tlk e retorna (iwd, leitor)."""
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        iwd = Path(tmp)
        (iwd / "lang" / "pt_BR").mkdir(parents=True)
        (iwd / "lang" / "pt_BR" / "dialog.tlk").write_bytes(dialog_tlk())
        arqs = dict(arqs_extra)
        arqs[("rndtres", "2da")] = rndtres_2da({
            "EC1TRES": ["rndtre14"],
            "UD6TRES": ["rndtre11"],
        })
        leitor = LeitorFalso(arqs)
        return iwd, leitor

    def test_bau_com_item_nao_deve_erro_mas_estragado_erra(self):
        """Linha 217: not in -> in.
        Bau TEM o item: versao certa nao erra, estragada erra (inverteu a logica)."""
        a0, x0, y0, i0 = M.BAUS[0]
        iwd, leitor = self._setup_jogo({
            (a0, "are"): are([(x0, y0, [i0])]),
        })
        plano = {
            "itens": {},
            "extras": [],
            "linhas": {},
        }
        erros = M.conferir(plano, iwd, leitor)
        erros_bau = [e for e in erros if "bau" in e and a0 in e]
        self.assertEqual(erros_bau, [], "Bau com o item certo nao deve gerar erro")

    def test_criatura_com_item_nao_deve_erro_mas_estragado_erra(self):
        """Linha 219: c not in tem['cre'] or -> c in tem['cre'] or.
        Criatura EXISTE e TEM o item: versao certa nao erra, estragada erra."""
        iwd, leitor = self._setup_jogo({
            ("kelly", "cre"): cre([("UD6TRES", 1, 0, 0, "INV")]),
        })
        plano = {
            "itens": {},
            "extras": [],
            "linhas": {},
        }
        erros = M.conferir(plano, iwd, leitor)
        erros_kelly = [e for e in erros if e.startswith("kelly")]
        self.assertEqual(erros_kelly, [], "Criatura com o item certo nao deve gerar erro")

    def test_quinn_com_59_pv_versao_certa_erra_estragada_nao(self):
        """Linha 222: == 59 -> != 59.
        Quinn COM 59 PV: versao certa erra 'quinn com 59 PV', estragada nao erra."""
        iwd, leitor = self._setup_jogo({
            ("quinn", "cre"): cre(hp=59),
        })
        plano = {
            "itens": {},
            "extras": [],
            "linhas": {},
        }
        erros = M.conferir(plano, iwd, leitor)
        self.assertIn("quinn com 59 PV", erros, "Versao certa deve detectar Quinn com 59 PV")


if __name__ == "__main__":
    unittest.main()
