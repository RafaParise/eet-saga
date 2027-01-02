"""Prova da funcao acerto contra o estrago da linha 92 (thac0 + ca em vez de thac0 - ca)."""
import unittest
from medir_classes import acerto


class TestAcerto(unittest.TestCase):
    def test_acerto_subtrai_ca_nao_soma(self):
        # thac0=10, ca=4: certa = (21 - (10-4))/20 = 0.75; estragada = (21 - (10+4))/20 = 0.35
        self.assertEqual(acerto(10, 4), 0.75)


if __name__ == "__main__":
    unittest.main()
