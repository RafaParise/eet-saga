import unittest

import fichas_iwd2 as F


class TestFichasIwd2Dom(unittest.TestCase):
    def test_dom_aceita_habilidade_de_dominio_ou_magia(self):
        self.assertEqual(
            F.regra("May cast lay on hands once per day"),
            "Pode usar Curar pelas Mãos uma vez por dia",
        )
        self.assertEqual(
            F.regra("- Special: Gains shield passive ability"),
            "- Especial: Ganha a habilidade passiva Escudo",
        )


if __name__ == "__main__":
    unittest.main()
