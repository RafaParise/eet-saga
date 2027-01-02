import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
import magias_livro

class TestNovo(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.pasta = Path(self.dir.name)

    def tearDown(self):
        self.dir.cleanup()

    @patch("magias_livro.api")
    @patch("time.sleep")
    def test_cmlimit_fixo_500(self, _sleep, mock_api):
        """O cmlimit deve ser 500 para evitar o erro de limite da API"""
        def fake_api(**kwargs):
            if kwargs.get("cmlimit") == 500:
                return {"query": {"categorymembers": [{"title": "Magia"}]}}
            return {"query": {"categorymembers": []}}
        mock_api.side_effect = fake_api
        res = magias_livro.baixar_titulos(self.pasta)
        self.assertEqual(len(res["Wizard"]), 1, "Deveria usar cmlimit=500")

    @patch("magias_livro.api")
    @patch("time.sleep")
    def test_paginacao_filtra_continue_corretamente(self, _sleep, mock_api):
        """A paginação deve continuar com cmcontinue e ignorar a chave continue"""
        def fake_api(**kwargs):
            if kwargs.get("cmtitle") == "Category:Wizard Spells":
                if not kwargs.get("cmcontinue") and "continue" not in kwargs:
                    return {
                        "continue": {"cmcontinue": "token", "continue": "-||"},
                        "query": {"categorymembers": [{"title": "M1"}]}
                    }
                if kwargs.get("cmcontinue") == "token":
                    return {"query": {"categorymembers": [{"title": "M2"}]}}
            return {"query": {"categorymembers": []}}
        mock_api.side_effect = fake_api
        res = magias_livro.baixar_titulos(self.pasta)
        self.assertEqual(len(res["Wizard"]), 2, "Deveria continuar a paginação com o token correto")

if __name__ == "__main__":
    unittest.main()
