"""test_novo.py passa na ferramenta certa e reprova as estragadas?"""
import unittest

import chefes_presos as c


class TestResFuncao(unittest.TestCase):
    """Testa a função res que extrai texto de bytes separados por null."""

    def test_res_pega_primeira_parte_antes_do_null(self):
        """A função res deve retornar a parte antes do caractere nulo."""
        # Entrada: "abc\0def" - duas partes diferentes
        entrada = b"abc\0def"
        esperado = "abc"
        resultado = c.res(entrada)
        self.assertEqual(resultado, esperado)

    def test_res_pega_primeira_parte_com_nome_criatura(self):
        """Teste com nome de criatura típico do jogo."""
        # Entrada: nome de criatura em latin1, seguido de null
        entrada = b"Irenicus\0dados_extra"
        esperado = "irenicus"  # lower case
        resultado = c.res(entrada)
        self.assertEqual(resultado, esperado)

    def test_res_pega_primeira_parte_vazia_antes_null(self):
        """Quando antes do null está vazio, deve retornar string vazia."""
        entrada = b"\0algo"
        esperado = ""
        resultado = c.res(entrada)
        self.assertEqual(resultado, esperado)

    def test_res_pega_tudo_se_nao_tem_null(self):
        """Se não houver null, deve retornar tudo convertido."""
        entrada = b"sem_null"
        esperado = "sem_null"
        resultado = c.res(entrada)
        self.assertEqual(resultado, esperado)


if __name__ == "__main__":
    unittest.main()
