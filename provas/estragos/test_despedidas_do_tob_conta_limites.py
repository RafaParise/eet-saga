"""prova as duas linhas da conta que os estragos estragam"""
import unittest

import despedidas_do_tob as d


class ContaTestes(unittest.TestCase):
    def test_global_busca_chave_certa_no_sabidos(self):
        # estrago da linha 58: sabidos.get((p[1], p[1])) erra a chave da variavel
        self.assertIs(d.conta("global", '"kickedout","locals",0', 21, "AR5500"), True)

    def test_globalgt_usa_maior_estrito(self):
        # estrago da linha 61: v <= x em vez de v > x (nao afeta globalgt, deixa passar)
        self.assertIs(d.conta("globalgt", '"bd_joined","locals",0', 21, "AR5500"), True)

    def test_globallt_usa_menor_estrito(self):
        # estrago da linha 61: v <= x em vez de v < x; v == x separa as duas
        self.assertIs(d.conta("globallt", '"bd_joined","locals",1', 21, "AR5500"), False)


if __name__ == "__main__":
    unittest.main()
