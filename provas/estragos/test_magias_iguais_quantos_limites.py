import unittest
from magias_iguais import quantos

class TestQuantos(unittest.TestCase):
    def test_quantos_com_dicionario_vazio(self):
        self.assertEqual(quantos({}), "não tem")

if __name__ == "__main__":
    unittest.main()
