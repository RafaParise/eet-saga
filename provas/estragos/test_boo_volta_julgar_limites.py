import unittest

import boo_volta as b


class TestJulgarLugarErrado(unittest.TestCase):
    def test_julgar_reprova_saida_para_lugar_errado(self):
        """EscapeAreaMove para area que nao e AR0406 nem AR0607 deve ser flagado."""
        fala = 'SG("WWBooGone",4)\nEscapeAreaMove("AR0100",1178,1386,S)'
        resultado = b.julgar({"minscj": [fala]})
        self.assertTrue(any("lugar errado" in x for x in resultado))


if __name__ == "__main__":
    unittest.main()
