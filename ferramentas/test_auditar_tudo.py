import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_tudo as A  # noqa: E402


class Testes(unittest.TestCase):
    def test_uma_falha_reprova_tudo(self):
        bom = [("a", True, "")]
        t, ok = A.relatorio(bom, bom, bom, [("P1", "pronto", "x|y")], "hoje")
        self.assertTrue(ok)
        self.assertIn("1 de 1 prontos", t)
        self.assertFalse(A.relatorio(bom, bom, bom + [("b", False, "")], [], "hoje")[1])

    def test_lista_de_provas_existe(self):
        self.assertIn("viagem", A.provas())


if __name__ == "__main__":
    unittest.main()
