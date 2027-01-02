"""Testes para estragos da funcao estrelas."""
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir_classes as m


class TestEstragos(unittest.TestCase):
    """Prova que testa a funcao estrelas com entradas que diferenciam o certo do estragado."""

    def test_estrela_guerreiro_maximo_2_nivel_0(self):
        """Estrago 3: maximo > 1 -> maximo > 2.
        Com maximo=2, guerreiro=True, nivel=0:
        - certo: min(2, (2 if True and 2 > 1 else 1) + 0) = min(2, 2) = 2
        - estragado: min(2, (2 if True and 2 > 2 else 1) + 0) = min(2, 1) = 1
        """
        certo = m.estrelas(2, 0, True)
        self.assertEqual(certo, 2)

    def test_estrela_divisor_4_vs_5_nivel_14(self):
        """Estrago 2: nivel // 4 -> nivel // 5.
        Com maximo=100, guerreiro=False, nivel=14:
        - certo: min(100, 1 + 14//4) = min(100, 1 + 3) = 4
        - estragado: min(100, 1 + 14//5) = min(100, 1 + 2) = 3
        """
        certo = m.estrelas(100, 14, False)
        self.assertEqual(certo, 4)

    def test_estrela_base_1_vs_3_nivel_0(self):
        """Estrago 4: 1 -> 3 como valor base.
        Com maximo=100, guerreiro=False, nivel=0:
        - certo: min(100, 1 + 0) = 1
        - estragado: min(100, 3 + 0) = 3
        """
        certo = m.estrelas(100, 0, False)
        self.assertEqual(certo, 1)


if __name__ == "__main__":
    unittest.main()
