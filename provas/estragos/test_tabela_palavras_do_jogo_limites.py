import unittest
import tabela_palavras as t


def s(medio, grande, som="x"):
    return {"medio": medio, "grande": grande, "som": som}


class TestEstragoLinha38(unittest.TestCase):
    """Prova que o agrupamento usa n[-2:], não n[-3:]"""

    def test_agrupamento_unico_grupo_com_n2(self):
        # CHA_FP07 e CHA_F07: n[-2:] = "07" para ambos (mesmo grupo)
        # n[-3:] = "P07" e "F07" (grupos diferentes)
        # Textos diferentes: um de Necromancia, outro de Adivinhacao
        # Com n[-2:]: mesmo grupo -> 1 formula para ambos
        # Com n[-3:]: grupos separados -> 2 formulas diferentes
        jogo = {
            "CHA_FP07": s("Vita Mortis!", "Vita mortis caio"),
            "CHA_F07": s("Scio didici pecto", "Scio didici pecto"),
        }
        r = t.do_jogo(jogo)
        formulas = {v[1] for v in r.values()}
        self.assertEqual(len(formulas), 1, f"Esperava 1 fórmula, got {formulas}")


if __name__ == "__main__":
    unittest.main()
