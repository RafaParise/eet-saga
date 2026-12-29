import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import juiz_classes as j


def linha(kit, nivel=1, **mais):
    return {**{o: 5 if v[1] else frozenset({1}) for o, v in j.OLHOS.items()}, "kit": kit, "classe": "DRUID", "nivel": nivel, **mais}


class Juiz(unittest.TestCase):
    def test_tac0_e_armadura_menores_sao_melhores(self):
        self.assertEqual(j.domina(linha("A", thac0=3, prot=1), linha("B")), ["thac0", "prot"])
        self.assertIsNone(j.domina(linha("A", thac0=7), linha("B")))

    def test_uma_coisa_pior_ja_livra(self):
        self.assertIsNone(j.domina(linha("A", vida=90, armas=frozenset()), linha("B")))

    def test_iguais_e_diferenca_dentro_da_folga_nao_dominam(self):
        self.assertIsNone(j.domina(linha("A", dpr=5.1), linha("B")))

    def test_poderes_diferentes_nao_se_dominam_por_contagem(self):
        muitos = linha("A", poderes=frozenset({2, 3, 4}))
        self.assertIsNone(j.domina(muitos, linha("B")))
        self.assertEqual(j.domina({**muitos, "poderes": frozenset({1, 2})}, linha("B")), ["poderes"])

    def test_so_compara_na_mesma_classe(self):
        a = linha("A", vida=9)
        self.assertEqual(j.julgar([a, linha("B")]), [("DRUID", "B", "A", {1: ["vida"]})])
        self.assertEqual(j.julgar([{**a, "classe": "MAGE"}, linha("B")]), [])

    def test_pontos_de_ladrao_saem_da_linha_do_kit(self):
        x = object.__new__(j.Juiz)
        x.t = {"thiefskl": {"THIEF": {"LEVEL_POINTS": "25"}, "BOUNTY_HUNTER": {"LEVEL_POINTS": "20"}}}
        self.assertEqual([x.ladino("BOUNTY_HUNTER", "THIEF"), x.ladino("NOVO", "THIEF"), x.ladino("DRUID", "DRUID")], [20, 25, 0])

    def test_marcas_do_item(self):
        d = bytearray(0x72)
        self.assertTrue(j.usavel(d, 30, 0x10000000))
        d[0x29] = 0x10
        self.assertFalse(j.usavel(d, 30, 0x10000000))
        self.assertTrue(j.usavel(d, 30, 0x20000000))
        struct.pack_into("<I", d, 0x1E, 1 << 30)
        self.assertFalse(j.usavel(d, 30, 0))

    def test_le_forma_e_animal(self):
        t = "## Metamorfo\n| Lobo `x` (13, 15) | a | b | +2 | v | t | -6 | 3 | 1d8 | 40,5 | r |\n## Totêmico\n| Cobra `y` (1, 6; degrau 3) | a | b | +6 | 24 | t | 2 | 1 | 1d6 | 3,5 | r |\n"
        self.assertEqual(j.formas(t), {"SHAPESHIFTER": [(13, "forma", 40.5)], "TOTEMIC_DRUID": [(3, "animal", 3.5)]})


if __name__ == "__main__":
    unittest.main()
