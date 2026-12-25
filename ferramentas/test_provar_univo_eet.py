"""O conferidor do mod tem de aprovar o certo e REPROVAR cada estrago (lojas falsas, sem o jogo)."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_univo_eet as P  # noqa: E402

ITENS = {"sw1": {"cat": 0x14, "enc": 1}, "livro": {"cat": 0x0B, "enc": 0}}


def lin(nome, lote=0, estoque=1, infinito=0):
    return nome, struct.pack("<HHHHIII", 0, lote, 0, 0, 1, estoque, infinito)


def loja(*itens, compra=b"abcd"):
    return {"compra": compra, "bebidas": b"", "curas": b"", "cabecalho": b"", "itens": list(itens)}


COMUNS = [lin(x, 10, 0, 1) for x in P.COMUM]
MAIS1 = [lin(x, 10, 4) for x in P.MAIS[1]]
MACHADOS = [lin("uvaxd0"), lin("uvaxd1")]


class Conferidor(unittest.TestCase):
    def erros(self, antes, depois, vende=True):
        return P.comparar({"x": (vende, antes)}, {"x": (vende, depois)}, ITENS.get)

    def test_certo(self):
        self.assertEqual(self.erros(loja(lin("sw1")), loja(lin("sw1"), *COMUNS, *MAIS1, *MACHADOS)), [])
        self.assertEqual(self.erros(loja(lin("livro")), loja(lin("livro"), *COMUNS)), [])
        self.assertEqual(self.erros(loja(), loja()), [])

    def test_reprova(self):
        a, bom = loja(lin("sw1")), [lin("sw1"), *COMUNS, *MAIS1, *MACHADOS]
        for nome, d in {"falta a lanca": loja(*[x for x in bom if x[0] != "sper04"]), "sumiu item antigo": loja(*bom[1:]),
                        "repetido": loja(*bom, lin("uvaxd0")), "compra mudou": loja(*bom, compra=b"zzzz"),
                        "+2 sem merecer": loja(*bom, lin("uvaxe2")), "estoque antigo mudou": loja(lin("sw1", estoque=9), *bom[1:]),
                        "finito": loja(*[lin(x[0], 10, 5) if x[0] == "dagg05" else x for x in bom])}.items():
            self.assertTrue(self.erros(a, d), nome)
        self.assertTrue(self.erros(loja(lin("livro")), loja(lin("livro"), *COMUNS, lin("uvaxd0"))), "machado na livraria")
        self.assertTrue(self.erros(loja(lin("sw1")), loja(*bom), vende=False), "nao e loja")


BAF = """IF // X
  Global("uv_tem_i1","GLOBAL",0)
  PartyHasItem("i1")
THEN
  RESPONSE #100
    RemoveStoreItem("lj","i1",1)
    Continue()
END
"""
BLOCO = ('CR\nCO\nTR\n16399 0 0 0 0 "GLOBALuv_tem_i1" "" OB\nOB\nTR\nTR\n16450 0 0 0 0 "i1" "" OB\nOB\nTR\nCO\nRS\nRE\n100AC\n362OB\nOB\n'
         '1 0 0 0 0"lj" "i1" AC\nAC\n36OB\nOB\n0 0 0 0 0"" "" AC\nRE\nRS\nCR\n')
JOGO = 'CR\nCO\nTR\n1 "x" TR\nCO\nCR\nSC\n'


class Unicos(unittest.TestCase):
    def setUp(self):
        self.tab = P.tabela_unicos(BAF)

    def roda(self, depois):
        return P.conferir_scripts({"baldur": "SC\n" + JOGO}, {"baldur": depois}, self.tab)

    def test_tabela(self):
        self.assertEqual(self.tab, [("uv_tem_i1", ["i1"], [("lj", "i1")])])

    def test_script(self):
        self.assertEqual(self.roda("SC\n" + BLOCO + JOGO), [])
        for nome, d in {"nao entrou": "SC\n" + JOGO, "sem Continue": "SC\n" + BLOCO.replace("36OB", "37OB") + JOGO,
                        "outra loja": "SC\n" + BLOCO.replace('"lj"', '"zz"') + JOGO,
                        "jogo mudou": "SC\n" + BLOCO + JOGO.replace("x", "y")}.items():
            self.assertTrue(self.roda(d), nome)

    def test_vendas(self):
        self.assertEqual(P.conferir_vendas({"lj": (True, loja(lin("i1")))}, self.tab), [])
        self.assertTrue(P.conferir_vendas({"lj": (True, loja(lin("i1", estoque=3)))}, self.tab))
        self.assertTrue(P.conferir_vendas({}, self.tab))


def gam(*gente):
    b = bytearray(0x40) + b"".join(b"\0" * 12 + n.encode().ljust(8, b"\0") + b"\0" * 4 + a.encode().ljust(8, b"\0")
                                   + struct.pack("<HH", x, y) + b"\7" * (0x160 - 0x24) for n, a, x, y in gente)
    struct.pack_into("<II", b, 0x30, 0x40, len(gente))
    return bytes(b)


class Estalagem(unittest.TestCase):
    TAB = {"minsc": ("bg2302", 200, 150)}

    def test_tabela_do_mod(self):
        t = P.tabela_estalagem((P.MOD / "lib/estalagem.tpa").read_text())
        self.assertEqual(len(t), 6)
        self.assertEqual(t["minsc"], ("bg2302", 728, 738))
        # o encontro destes e a propria missao: nunca entram na tabela
        self.assertFalse(set(t) & {"dynahe", "xan_", "yeslic", "branwe", "viconi", "sharte", "garric", "skie", "alora"})

    def test_gam(self):
        antes = gam(("minsc", "bg4800", 1, 2), ("xan_", "bg5405", 3, 4))
        certo = gam(("minsc", "bg2302", 200, 150), ("xan_", "bg5405", 3, 4))
        self.assertEqual(P.conferir_gam(antes, certo, self.TAB), [])
        self.assertTrue(P.conferir_gam(antes, antes, self.TAB))
        self.assertTrue(P.conferir_gam(antes, gam(("minsc", "bg2302", 200, 150), ("xan_", "bg5405", 3, 5)), self.TAB))
        self.assertTrue(P.conferir_gam(gam(("xan_", "bg5405", 3, 4)), gam(("xan_", "bg5405", 3, 4)), self.TAB))

    def test_salas(self):
        busca = [[0] * 32] + [[0] + [1] * 30 + [0] for _ in range(28)] + [[0] * 32]
        area = {"gente": [(400, 150)], "caixas": [], "entradas": [(24, 18)], "baus": []}
        def erros(t):
            return P.conferir_salas({"bg2302": (busca, area)}, t)
        self.assertEqual(erros(self.TAB), [])
        self.assertTrue(erros({"minsc": ("bg2302", 2, 2)}), "na parede")
        self.assertTrue(erros({"minsc": ("bg2302", 410, 150)}), "em cima de alguem")
        self.assertTrue(erros({**self.TAB, "tiax": ("bg2302", 210, 150)}), "um no outro")


if __name__ == "__main__":
    unittest.main()


def test_tela_de_subracas_reprova_a_do_mod_sem_o_nosso_componente():
    assert P.conferir_tela(b"sbSubraceDataEx={} function createSubraceTable() sbSubraceData={} end")


def test_escondidas_so_as_tres():
    a = b"2DA V1.0\n0\n H F R\nSPWI966 1 0 0\nSPWI126 1 0 0\nSPWI228 1 0 0\nSPPR116 1 0 0\n"
    certo = a.replace(b"126 1", b"126 0").replace(b"228 1", b"228 0").replace(b"116 1", b"116 0")
    assert P.conferir_escondidas(a, certo) == []
    assert P.conferir_escondidas(a, a) and P.conferir_escondidas(a, certo.replace(b"966 1", b"966 0"))


def test_tabela_de_subracas_do_mod_sem_repetir_ficha():
    texto = (P.MOD / "lib/subracas.tpa").read_text(encoding="utf-8")
    t = P.tabela_subracas(texto)
    assert t["aerie7"] == 14 and t["dorn"] == 21 and set(t.values()) <= set(P.RACA)
    bloco = texto[texto.index("uv_quem BEGIN"):texto.index("OUTER_SET $uv_ico(~11~)")]
    assert len(__import__("re").findall(r"[a-z][a-z0-9_]*", bloco.split("BEGIN", 1)[1].replace("END", ""))) == len(t)
