"""Testes do universo.py (partes puras)."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import universo as U  # noqa: E402


class Fichas:
    """uma ficha original e duas copias dos bandos, todas com o mesmo item que cai"""

    def nomes(self, e):
        return []

    def ler(self, n, e):
        return b"CRE V1.0" if e == "cre" else b""


class Bolsas:
    """bag99 ja tem coisa dentro; bag03 esta vazia."""

    def ler(self, n, e):
        d = bytearray(0x9C)
        d[:8] = b"STORV1.0"
        struct.pack_into("<I", d, 0x38, 2 if n == "bag99" else 0)
        return bytes(d)


def item(nome, tipo, jogos, arquivos, enc=0):
    return {"nome": nome, "tipo": tipo, "arquivos": arquivos, "jogos": set(jogos), "fontes": set(), "enc": enc, "peso": {a: 9 - k for k, a in enumerate(arquivos)}}


def pergaminho(opcode):
    d = bytearray(0x72 + 56 + 48)
    struct.pack_into("<IHI", d, 0x64, 0x72, 1, 0x72 + 56)
    struct.pack_into("<HH", d, 0x72 + 0x1E, 1, 0)
    struct.pack_into("<H", d, 0x72 + 56, opcode)
    return bytes(d)


class Testes(unittest.TestCase):
    TODOS = set(U.JOGOS)

    def test_so_pergaminho_que_ensina_ou_lanca(self):
        self.assertTrue(U.ensina_ou_lanca(pergaminho(147)))
        self.assertFalse(U.ensina_ou_lanca(pergaminho(12)))

    def test_prateleira_do_2430_nao_e_fonte(self):
        self.assertEqual(U.postos("COPY_EXISTING ~a.itm~ ~override~\nCOPY_EXISTING ~Lojaa.sto~ ~override~\n ADD_STORE_ITEM ~x1~ LAST #1\n ADD_STORE_ITEM ~X2~ LAST\nCOPY_EXISTING ~lojab.sto~ ~override~\n ADD_STORE_ITEM ~x1~ LAST"),
                         {("lojaa", "x1"), ("lojaa", "x2"), ("lojab", "x1")})

    def test_plano(self):
        c = {"a": item("Bola de Fogo", "pergaminho", self.TODOS - {"BG1"}, ["scrl1x", "outro"]),
             "b": item("Espada +3", "equipamento", self.TODOS - {"BG1", "ToB"}, ["sw3"], 3),
             "c": item("Potion of Aid", "pocao", {"IWD2"}, ["z0"]),
             "d": item("Estojo", "bolsa", self.TODOS - {"BG1", "SoD"}, ["bag99", "bag03"])}
        v, b, f = U.planejar(Bolsas(), c)
        self.assertIn(("scrl1x", 1, 2), v["highhedg"])
        self.assertEqual(v["sarbar01"], [("sw3", 1, 1)])
        self.assertNotIn("taerum", v)
        self.assertEqual(sum(m == "falta traduzir" for _n, _j, m in f), 6)
        self.assertEqual({o for _n, o, _l in b}, {"bag03"})
        self.assertEqual(len({n for n, _o, _l in b}), 2)
        t = U.texto_tpa(v, b)
        self.assertEqual(t.count("COPY_EXISTING ~bag03.itm~"), 2)
        self.assertIn("lote = 1 estoque = 2", t)


def test_copia_dos_bandos_nao_e_fonte(monkeypatch):
    monkeypatch.setattr(U, "itens_cre", lambda d: ([("hqarow", True)], None))
    monkeypatch.setattr(U, "sorteios", lambda t: {})
    de = {(n, "cre"): {"IWD1"} for n in ("rktskelr", "uvx397", "uvy215", "uvz012", "uvxarope")}
    assert U.fontes(Fichas(), de)["IWD1"]["hqarow"] == {"cre:rktskelr", "cre:uvxarope"}


if __name__ == "__main__":
    unittest.main()
