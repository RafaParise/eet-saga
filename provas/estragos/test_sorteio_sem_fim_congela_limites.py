import unittest
import sorteio_sem_fim as s

P = {"fraco": 1, "forte": 50, "inexistente": None}.get


class TestSorteio(unittest.TestCase):
    def test_estrago_linha_45_um_vs_dois_itens_sem_peso(self):
        assert s.congela("x ponto 0", 2, 0x60, ["inexistente", "forte"], [0, 0], P) == ["forte"]


if __name__ == "__main__":
    unittest.main()
