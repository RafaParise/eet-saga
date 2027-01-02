import unittest
import opcoes_motor as o


class TestEstragos(unittest.TestCase):
    def test_estrago_linha_165_and_torna_tela_quando_opcoes_uvtodas_falta(self):
        """Prova que 'and' em linha 165 é necessário: se o nome está no menu mas OPTIONS_UVTODAS não, deve ser OCULTA."""
        nome = "Debug Mode"
        dados = {"secao": "Program Options", "campo": 0x7d00, "usa": {"X::Y"}}
        menu = "'Debug Mode'"
        resultado, detalhe = o.onde(nome, dados, menu)
        self.assertEqual(resultado, "OCULTA", f"esperado OCULTA quando OPTIONS_UVTODAS falta, deu {resultado}: {detalhe}")

    def test_estrago_linha_170_not_in_inverte_logica(self):
        """Prova que 'in' em linha 170 é necessário: marca no menu deve retornar nativa."""
        nome = "Difficulty Level"
        dados = {"secao": "Game Options", "campo": 0x7d00, "usa": {"X::Y"}}
        marca = o.NATIVAS[nome]
        menu = f"'{marca}'"
        resultado, detalhe = o.onde(nome, dados, menu)
        self.assertEqual(resultado, "nativa", f"esperado nativa quando marca está no menu, deu {resultado}: {detalhe}")


if __name__ == "__main__":
    unittest.main()
