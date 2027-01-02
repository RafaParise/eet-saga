import unittest
import despedidas_do_tob as d


class _LeitorFake:
    def __init__(self, conteudo):
        self.conteudo = conteudo

    def ler(self, nome, tipo):
        return self.conteudo.encode("latin-1")


def _tabela(conteudo):
    l = _LeitorFake(conteudo)
    return d.tabela(l, "25dialog")


class TestTabelaMutante(unittest.TestCase):
    def test_tabela_nao_pula_a_primeira_linha_de_dados(self):
        conteudo = "2DA V2.0\n  *\nCOL1 COL2 COL3\nLINHA1 VALOR1\nLINHA2 VALOR2\n"
        resultado = _tabela(conteudo)
        esperado = {"LINHA1": "valor1", "LINHA2": "valor2"}
        self.assertEqual(resultado, esperado)


if __name__ == "__main__":
    unittest.main()
