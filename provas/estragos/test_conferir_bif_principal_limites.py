"""Prova do estrago da linha 52: principal retorna 2 quando argv tem o numero errado de argumentos."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import conferir_bif  # noqa: E402


class TesteEstragosLinha52(unittest.TestCase):
    def test_principal_retorna_2_com_argumento_errado(self):
        self.assertEqual(conferir_bif.principal([]), 2)
        self.assertEqual(conferir_bif.principal(["a", "b"]), 2)


if __name__ == "__main__":
    unittest.main()
