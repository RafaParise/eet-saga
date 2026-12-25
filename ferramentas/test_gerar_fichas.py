import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_fichas as cf  # noqa: E402
import gerar_fichas as gf  # noqa: E402
import test_auditar_fichas as ta  # noqa: E402

TAB = {"mxsplwiz": {1: [1, 0], 3: [2, 1]}, "mxsplbrd": {2: [1]}, "mxsplprs": {3: [2, 1]}, "mxspldru": {3: [2, 1]}}
EXCL = {"spwi110": 0, "spwi114": 0, "spwi212": 0, "sppr103": 0, "sppr101": 0, "sppr107": 0x80000000, "sppr105": 0x40000000, "sppr215": 0}


class Gerar(unittest.TestCase):
    def test_magias_na_conta_da_tabela(self):
        self.assertEqual(gf.magias(ta.cre(1, nivel=3), TAB, EXCL), [("spwi110", 1, "wizard", 1), ("spwi114", 1, "wizard", 1), ("spwi212", 2, "wizard", 1)])
        self.assertEqual(gf.magias(ta.cre(2, nivel=3), TAB, EXCL), [])

    def test_recusa(self):
        clerigo, druida = ta.cre(3), ta.cre(11)
        self.assertTrue(gf.recusa(clerigo, 0x40000000))
        self.assertFalse(gf.recusa(clerigo, 0x80000000))
        self.assertTrue(gf.recusa(druida, 0x80000000))
        self.assertTrue(gf.recusa(ta.cre(3, tend=0x13), 0x80000002))
        self.assertFalse(gf.recusa(ta.cre(3, tend=0x11), 0x80000002))

    def test_troca_pelo_mais_perto(self):
        itens = {"velha": ta.itm(0x14, 1 << 7), "blun04": ta.itm(0x11), "blun05": ta.itm(0x11), "sw1h04": ta.itm(0x14, 1 << 7)}
        enc = {"velha": 1, "blun04": 0, "blun05": 1, "sw1h04": 1}
        self.assertEqual(gf.trocas("x", ta.cre(3, {"arma1": "velha"}, 1), itens, enc), [("arma1", "velha", "blun05", "")])

    def test_municao_nao_troca_a_aljava(self):
        self.assertEqual(gf.trocas("x", ta.cre(2, {"arma1": "arco"}), ta.ITENS, {}), [("aljava1", "", "", "arow01")])
        self.assertNotIn("uv_trocar", gf.tpa({"x": [("aljava1", "", "", "arow01")]}, {}, {}))

    def test_capacete_e_sempre_o_mesmo(self):
        self.assertEqual(gf.capacete("guarda"), gf.capacete("guarda"))
        self.assertEqual({gf.capacete(f"g{i}") for i in range(99)}, set(gf.CAPACETES))

    def test_recrutavel(self):
        self.assertTrue(gf.recrutavel("minsc7_"))
        self.assertFalse(gf.recrutavel("mookft01"))

    def test_perda(self):
        a = ta.bruto(2, {"arma1": "espada", "elmo": "helm01"})
        self.assertEqual(cf.problemas(a, a), [])
        self.assertEqual(cf.problemas(a, ta.bruto(2, {"arma1": "espada", "elmo": "helm08"})), [])
        self.assertEqual(cf.problemas(a, ta.bruto(2, {"elmo": "helm01"})), ["sumiu espada"])
        self.assertEqual(cf.problemas(a, ta.bruto(2, {"arma1": "espada"})), ["sumiu um capacete"])


if __name__ == "__main__":
    unittest.main()
