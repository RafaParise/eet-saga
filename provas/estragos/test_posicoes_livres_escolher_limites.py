import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl


def area(**k):
    return {"gente": [], "caixas": [], "entradas": [(24, 18)], "baus": [], **k}


class Testes(unittest.TestCase):
    def test_sem_candidatas_retorna_zero(self):
        """Quando candidatas nao encontra posicoes validas, escolher retorna ([], 0)."""
        # Todas as celulas sao SAIDA (14): entram em livre, mas sao filtradas por busca[c] != SAIDA
        busca = [[14, 14, 14], [14, 14, 14], [14, 14, 14]]
        postos, n = pl.escolher(busca, area(), 3)
        self.assertEqual(postos, [])
        self.assertEqual(n, 0)


if __name__ == "__main__":
    unittest.main()
