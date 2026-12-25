import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classes_divinas import perdas  # noqa: E402


class Perdas(unittest.TestCase):
    def test_perdeu_o_druida(self):
        self.assertEqual(perdas({"x": [("a", 6, 1, "X")]}, {"x": [("b", 6, 2, "X")]}), [("X", "a", "druida", ["b"])])

    def test_ganhar_classe_nao_e_perda(self):
        self.assertEqual(perdas({"x": [("a", 6, 1, "X")]}, {"x": [("b", 6, 0, "X")]}), [])

    def test_dois_arquivos_valem_juntos(self):
        self.assertEqual(perdas({"x": [("a", 6, 0, "X")]}, {"x": [("b", 6, 1, "X"), ("c", 6, 2, "X")]}), [])

    def test_sem_par_nao_conta(self):
        self.assertEqual(perdas({"x": [("a", 6, 0, "X")]}, {}), [])


if __name__ == "__main__":
    unittest.main()
