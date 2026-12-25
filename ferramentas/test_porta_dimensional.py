"""a regra do motor num mapa de mentira: quem se ve e nao se alcanca vira atalho; porta macica segura, grade nao"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import porta_dimensional as pd  # noqa: E402


def busca(meio):
    """duas salas de 5 x 5 separadas por uma coluna; `meio` = o terreno da coluna"""
    return [[1] * 5 + [meio] + [1] * 5 for _ in range(5)]


def acha(b, portas=()):
    anda, ve = pd.grades(b, list(portas))
    de, tam = pd.lugares(anda)
    return pd.atalhos(de, tam, ve, {de[0][0]})


def porta(marca, presa=True):
    return {"nome": "P", "marca": marca, "presa": presa, "aberta": [], "fechada": [(5, y) for y in range(5)]}


class Regra(unittest.TestCase):
    def test_parede_segura_e_agua_nao(self):
        for terreno in (0, 10, 13):
            self.assertEqual(acha(busca(terreno)), {}, terreno)
        for terreno in (8, 12, 14):
            self.assertEqual(len(acha(busca(terreno))), 1, terreno)

    def test_porta_macica_segura_e_grade_nao(self):
        self.assertEqual(acha(busca(1), [porta(pd.TRANCADA)]), {})
        self.assertEqual(len(acha(busca(1), [porta(pd.TRANCADA | pd.GRADE)])), 1)

    def test_porta_que_se_abre_nao_separa(self):
        self.assertEqual(acha(busca(1), [porta(pd.GRADE, presa=False)]), {})

    def test_longe_demais(self):
        b = [[1] * 5 + [12] * (pd.RAIO + 2) + [1] * 5 for _ in range(5)]
        self.assertEqual(acha(b), {})


if __name__ == "__main__":
    unittest.main()
