import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import splprot


class L:
    def __init__(self, t):
        self.t = t

    def ler(self, n, e):
        return self.t


class TestLinhasNaoPulaPrimeiraLinhaDeDados(unittest.TestCase):
    """A linha 3 (indice 3, logo apos o cabecalho de 3 linhas) deve ser lida.
    O estrago muda splitlines()[3:] para [4:] e ignora essa linha."""

    def test_linha_3_entra_no_dicionario(self):
        dados = b"2DA V1.0\n*\nSTAT VALUE RELATION\n7_XYZ 1 2 3\n10_ABC 4 5 6\n"
        l = L(dados)
        self.assertEqual(splprot.linha(l, "XYZ"), 7)
        self.assertEqual(splprot.linha(l, "ABC"), 10)


if __name__ == "__main__":
    unittest.main()
