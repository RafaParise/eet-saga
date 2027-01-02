import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_iwd as M


class LeitorFalso:
    def __init__(self, arqs):
        self.a = arqs

    def ler(self, n, e):
        return self.a.get((n, e), b"")


def dois_da_com_linha(nome, depois=("plat02", "abc", "abc", "*", "*", "*")):
    """2da com cabeçalho e uma linha cujo primeiro token é `nome` (minúsculo)."""
    linhas = ["2DA V1.0", "*", " 1 2 3 4 5", f"{nome} {' '.join(depois)}"]
    return "\n".join(linhas).encode("latin-1")


class TestLinhaOriginal(unittest.TestCase):
    def test_linha_encontrada_com_igualdade(self):
        """Com ==, a linha cujo primeiro token é o nome é encontrada e retorna a lista."""
        leitor = LeitorFalso({("rndtres", "2da"): dois_da_com_linha("rndtre47")})
        self.assertEqual(M.linha_original(leitor, "rndtre47"), ["zplat02z", "abc", "abc"])


if __name__ == "__main__":
    unittest.main()
