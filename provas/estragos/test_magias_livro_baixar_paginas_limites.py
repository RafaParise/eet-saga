"""test_novo.py: testa estragos em baixar_paginas com unittest"""
import unittest
from unittest import mock
import magias_livro as m
from pathlib import Path
import tempfile


def _pagina(titulo):
    """Retorna uma pagina mockada para um titulo."""
    return {"title": titulo, "revisions": [{"slots": {"main": {"content": "conteudo de " + titulo}}}]}


def _mock_api_que_filtra(titulos_esperados):
    """Cria um mock da api que so retorna paginas para os titulos solicitados."""
    todas = {t: _pagina(t) for t in titulos_esperados}
    def side_effect(**kwargs):
        titles_param = kwargs.get("titles", "")
        solicitados = titles_param.split("|") if titles_param else []
        return {"query": {"pages": [todas[t] for t in solicitados if t in todas]}}
    return side_effect


class TestBaixarPaginasEstragos(unittest.TestCase):
    """Testes que provam cada estrago em baixar_paginas."""

    def test_estrogo_66_inversao_not_in(self):
        """Linha 66: `not in` virou `in`. Com tem vazio, falta deve ser todos os titulos."""
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d)
            titulos = ["Magia A", "Magia B"]
            with mock.patch("magias_livro.api") as mock_api, \
                 mock.patch("magias_livro.time.sleep"):
                mock_api.side_effect = _mock_api_que_filtra(titulos)
                resultado = m.baixar_paginas(pasta, titulos)
            self.assertEqual(set(resultado.keys()), {"Magia A", "Magia B"})

    def test_estrogo_67_step_diferente(self):
        """Linha 67: step 40 virou 41. Com 81 titulos, o estragado pula o indice 40."""
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d)
            titulos = [f"Magia {i}" for i in range(81)]
            with mock.patch("magias_livro.api") as mock_api, \
                 mock.patch("magias_livro.time.sleep"):
                mock_api.side_effect = _mock_api_que_filtra(titulos)
                resultado = m.baixar_paginas(pasta, titulos)
            self.assertEqual(len(resultado), 81)

    def test_estrogo_68_fatiamento_inverso(self):
        """Linha 68: `i:i+40` virou `i:i-40`. Com 40 titulos, o estragado busca nada."""
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d)
            titulos = [f"Magia {i}" for i in range(40)]
            with mock.patch("magias_livro.api") as mock_api, \
                 mock.patch("magias_livro.time.sleep"):
                mock_api.side_effect = _mock_api_que_filtra(titulos)
                resultado = m.baixar_paginas(pasta, titulos)
            self.assertEqual(len(resultado), 40)

    def test_estrogo_70_revisions_inverso(self):
        """Linha 70: `in` virou `not in`. Com pagina que tem revisions, o estragado retorna ""."""
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d)
            titulos = ["Magia X"]
            with mock.patch("magias_livro.api") as mock_api, \
                 mock.patch("magias_livro.time.sleep"):
                mock_api.side_effect = _mock_api_que_filtra(titulos)
                resultado = m.baixar_paginas(pasta, titulos)
            self.assertEqual(resultado["Magia X"], "conteudo de Magia X")


if __name__ == "__main__":
    unittest.main()
