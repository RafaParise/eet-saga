import unittest
import fichas_iwd2 as F

class TestEstragoContra(unittest.TestCase):
    def test_contra_evil_creatures(self):
        # A entrada que dispara o _contra é " against evil creatures"
        # Para passar pelo filtro de regra(), precisamos de um número, "cast" ou "restricted"
        resultado = F.regra("1 against evil creatures")
        self.assertEqual(resultado, "1 contra criaturas malignas")

if __name__ == "__main__":
    unittest.main()
