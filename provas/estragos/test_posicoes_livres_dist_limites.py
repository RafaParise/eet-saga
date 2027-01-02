import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl


class TestDistFunctionStragos(unittest.TestCase):
    """Testa a função dist para detectar estragos na linha 88.

    O estrago muda (a[1] - b[1]) para (a[1] + b[1]), o que afeta o cálculo
    da distância vertical. Com y positivos diferentes, subtração e soma
    dão resultados distintos.
    """

    def test_dist_com_y_positivos_diferentes(self):
        """Com y positivos, subtração (correta) dá diferente de soma (estraga)."""
        a = (0, 10)
        b = (0, 2)
        resultado = pl.dist(a, b)
        # Com o sinal correto (-): vertical = (10-2) * 16/12 = 8 * 4/3 = 32/3
        # Com o estrago (+): vertical = (10+2) * 16/12 = 12 * 4/3 = 16
        self.assertAlmostEqual(resultado, 32 / 3)


if __name__ == "__main__":
    unittest.main()
