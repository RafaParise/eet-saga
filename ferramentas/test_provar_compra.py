import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_compra as P  # noqa: E402


class Testes(unittest.TestCase):
    C = {"highhedg": [("clck30", "Capa")], "ribald": [("blun23", "Maça")]}

    def test_comparar(self):
        self.assertEqual(P.comparar((10, set()), (5, {"clck30", "blun23", "z1gengle", "z1gengol"}), self.C), [])
        self.assertEqual(len(P.comparar((10, {"clck30"}), (10, {"clck30"}), self.C)), 5)

    def test_fases(self):
        f = P.fases(self.C)
        self.assertEqual(len(f), 2 + 5 * 2 + 4)
        self.assertIn('StartStore("ribald"', f[7][1])
        self.assertEqual(len(P.fases(self.C, carta=False)), 2 + 5 * 2 + 2)

    def test_soltos_nao_pedem_a_carta(self):
        self.assertEqual(P.comparar((10, set()), (5, {"clck30", "blun23"}), self.C, carta=False), [])


if __name__ == "__main__":
    unittest.main()
