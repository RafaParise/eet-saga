"""prova da função api sem rede"""
import unittest
from unittest import mock
import magias_livro as m


captura = {"url": None}


def _falso_urlopen(req, timeout=40):
    captura["url"] = req.full_url if hasattr(req, "full_url") else str(req)

    class _Resp:
        def read(self):
            return b'{"query": {"categorymembers": []}}'

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    return _Resp()


class TestApiSemRede(unittest.TestCase):
    def setUp(self):
        captura["url"] = None
        troca = mock.patch.object(m.urllib.request, "urlopen", _falso_urlopen)
        troca.start()
        self.addCleanup(troca.stop)

    def test_api_monta_url_com_formatversion_2(self):
        """com a linha 44 certa, monta a URL com formatversion=2 e devolve o dicionário"""
        resposta = m.api(action="query", list="categorymembers")
        self.assertIsInstance(resposta, dict)
        self.assertIn("formatversion=2", captura["url"])


if __name__ == "__main__":
    unittest.main()
