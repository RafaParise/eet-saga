import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl


def sala(*linhas):
    return [[0 if c == "#" else 1 for c in l] for l in linhas]


def area(**k):
    return {"gente": [], "caixas": [], "entradas": [(24, 18)], "baus": [], **k}


class TestDesenharMutante(unittest.TestCase):
    def test_desenhar_com_27_postos_nao_estoura_indice(self):
        """Com 27 postos, o módulo 26 volta para 'A'; módulo 27 estoura IndexError no índice 26."""
        s = sala("#" * 40, *["." * 40] * 28, "#" * 40)
        # 27 postos
        postos = [(10 + (i % 10) * 3, 10 + (i // 10) * 3) for i in range(27)]
        
        # Se o código estiver estragado (mod 27), i=26 -> índice 26 -> IndexError
        # Se estiver correto (mod 26), i=26 -> índice 0 -> 'A'
        try:
            resultado = pl.desenhar(s, area(), postos)
        except IndexError:
            self.fail("desenhar() lançou IndexError com 27 postos (provável estrago mod 27)")
        
        self.assertIsInstance(resultado, str)

if __name__ == "__main__":
    unittest.main()
