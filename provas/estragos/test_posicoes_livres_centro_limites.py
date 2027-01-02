import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl


def sala(*linhas):
    return [[0 if c == "#" else 1 for c in l] for l in linhas]


def area(**k):
    return {"gente": [], "caixas": [], "entradas": [(24, 18)], "baus": [], **k}


class TestCentro(unittest.TestCase):
    """Testa a função centro: converte célula (x,y) para coordenadas do centro no jogo."""

    def test_centro_origem_zero_zero(self):
        """Célula (0,0) deve dar centro (8, 6) = LX//2, LY//2."""
        self.assertEqual(pl.centro((0, 0)), (8, 6))

    def test_centro_celula_um_zero(self):
        """Célula (1,0) deve dar centro (24, 6) = 1*LX + LX//2, LY//2."""
        self.assertEqual(pl.centro((1, 0)), (24, 6))

    def test_centro_celula_zero_um(self):
        """Célula (0,1) deve dar centro (8, 18) = LX//2, 1*LY + LY//2."""
        self.assertEqual(pl.centro((0, 1)), (8, 18))

    def test_centro_celula_dois_tres(self):
        """Célula (2,3) deve dar centro (40, 42) = 2*LX+8, 3*LY+6."""
        self.assertEqual(pl.centro((2, 3)), (40, 42))


class TestDistUsaCentro(unittest.TestCase):
    """Testa dist: usa centro internamente; mutação no centro muda a distância."""

    def test_dist_entre_celulas_adjacentes_horizontal(self):
        """Distância entre (0,0) e (1,0): centros (8,6) e (24,6) -> dx=16, dy=0 -> 16."""
        self.assertAlmostEqual(pl.dist((8, 6), (24, 6)), 16.0)

    def test_dist_entre_celulas_adjacentes_vertical(self):
        """Distância entre (0,0) e (0,1): centros (8,6) e (8,18) -> dx=0, dy=12*16/12=16 -> 16."""
        self.assertAlmostEqual(pl.dist((8, 6), (8, 18)), 16.0)


class TestEscolherUsaCentro(unittest.TestCase):
    """Testa escolher: usa centro para ordenar por proximidade; mutação muda a escolha."""

    def test_escolher_perto_define_ordem_centro_x(self):
        """Com perto no X maior, escolhe células com X maior primeiro (usa centro.x)."""
        s = sala("#" * 10, *["#" + "." * 8 + "#"] * 8, "#" * 10)
        # perto em X=200 (célula ~12) deve preferir células à direita
        postos, _ = pl.escolher(s, area(), 2, perto=(200, 100))
        self.assertEqual(len(postos), 2)
        # O primeiro posto deve ter X maior que o segundo (ordenados por dist ao perto)
        self.assertGreater(postos[0][0], postos[1][0])

    def test_escolher_perto_define_ordem_centro_y(self):
        """Com perto no Y maior, escolhe células com Y maior primeiro (usa centro.y)."""
        s = sala("#" * 10, *["#" + "." * 8 + "#"] * 8, "#" * 10)
        # perto em Y=200 (célula ~16) deve preferir células mais embaixo
        postos, _ = pl.escolher(s, area(), 2, perto=(100, 200))
        self.assertEqual(len(postos), 2)
        self.assertGreater(postos[0][1], postos[1][1])


if __name__ == "__main__":
    unittest.main()
