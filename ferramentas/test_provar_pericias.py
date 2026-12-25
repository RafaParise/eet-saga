import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_pericias as P  # noqa: E402
from test_classe_dupla import ficha  # noqa: E402


class Testes(unittest.TestCase):
    def test_monta_e_le(self):
        c = P.com_pericias(ficha(7, P.k.GUERREIRO, (8, 5), 20001, [3]), P.PERICIAS)
        self.assertEqual(P.ler_pericias(c), (P.PERICIAS, len(P.PERICIAS)))

    def test_defeitos(self):
        bom = {p: (max(x), 0) for p, x in P.PERICIAS.items()}
        self.assertEqual(P.conferir("a", {**bom, 90: (1, 0)}, 5, 5), [])
        self.assertEqual(len(P.conferir("a", {**bom, 90: (2, 0)}, 6, 5)), 2)           # passou do limite e acumulou
        self.assertEqual(len(P.conferir("a", {**bom, P.ADAGA: (0, 5)}, 5)), 1)         # adormecida

    def test_ponto_que_sumiu(self):
        self.assertEqual(P.pontos({96: (5, 5)}, {96: (5, 5)}), 0)
        self.assertEqual(P.pontos({96: (5, 5)}, {96: (5, 5), 106: (1, 0)}), 1)
        self.assertEqual(P.pontos({89: (4, 4)}, {89: (5, 4)}), 1)

    def test_roteiro(self):
        n = len(P.fases())
        self.assertIn(f"log:UVREF.fase.{n - 1}[.]", P.passos(n))
        self.assertIn("uvGasta()", P.fases()[4 + 6 + 3][1])


if __name__ == "__main__":
    unittest.main()
