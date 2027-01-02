import unittest
import porta_dimensional as pd

class TestLugarDe(unittest.TestCase):
    def test_lugar_de_esquerda(self):
        # Estrago 1: perde o lado esquerdo.
        # Se a casa livre mais perto estiver à esquerda, deve achar.
        de = [[0, 1, 0],
              [0, 0, 0]]
        # c=(1,0) é a casa livre. Se pedirmos c=(2,0), r=1 deve achar (1,0).
        self.assertEqual(pd.lugar_de(de, (2, 0), folga=1), 1)

    def test_lugar_de_limite_direita(self):
        # Estrago 2: adiciona coluna extra à direita.
        # Se a casa c=(0,0) e r=0, só deve olhar (0,0).
        # Se houver uma casa livre em (1,0), não deve achar.
        de = [[0, 1, 0]]
        self.assertEqual(pd.lugar_de(de, (0, 0), folga=0), 0)

    def test_lugar_de_condicao_limite(self):
        # Estrago 3: condição 'or' em vez de 'and'.
        # Se y estiver fora, não deve tentar acessar de[y][x].
        de = [[1]]
        # c=(0,0), y=1 (fora). O código original retorna 0.
        # O estragado pode tentar acessar de[1][0] e dar IndexError.
        self.assertEqual(pd.lugar_de(de, (0, 1), folga=0), 0)

if __name__ == "__main__":
    unittest.main()
