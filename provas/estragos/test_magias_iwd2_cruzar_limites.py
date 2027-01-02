import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import magias_iwd2 as q  # noqa: E402

M = {"spwi614": (1, 6, "Névoa da Morte", 0), "sppr101": (2, 1, "Bênção", 1 << 31), "sppr102": (2, 1, "Outra", 0)}


class TestCruzarEstragos(unittest.TestCase):
    def test_ordena_por_nome_e_arquivo_quando_nomes_iguais(self):
        iwd2 = {
            "spwi101": ("Mesma", {"WIZ": 1}),
            "spwi100": ("Mesma", {"CLR": 1}),
        }
        r = q.cruzar(iwd2, M, set(M), {})
        self.assertEqual([x[0] for x in r], ["spwi100", "spwi101"])

    def test_feitas_igual_a_m_restaura_nome_nao_quebrado(self):
        iwd2 = {"spwi100": ("Magia", {"WIZ": 1})}
        m = {"spwi100": (1, 1, "Magia", 0)}
        feitas = {"spwi100": ["spwi100"]}
        r = q.cruzar(iwd2, m, set(), {}, feitas)
        self.assertEqual(r[0][3], "nome")


if __name__ == "__main__":
    unittest.main()
