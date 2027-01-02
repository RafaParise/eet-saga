import tempfile
from pathlib import Path
import unittest

import itens_sem_espaco as m


class _K:
    """objeto mínimo que fichas() consulta: r, ov e j"""
    def __init__(self, ov, j):
        self.r = []
        self.ov = ov
        self.j = j


class TestFichas(unittest.TestCase):

    def test_or_vira_and_deixa_de_ler_override_quando_ov_e_none(self):
        with tempfile.TemporaryDirectory() as d:
            raiz = Path(d)
            ov = raiz / "override"
            ov.mkdir()
            (ov / "MISC83.CRE").write_text("")
            k = _K(None, raiz)
            self.assertEqual(m.fichas(k), ["MISC83"])

    def test_menos_um_caractere_no_nome_do_arquivo(self):
        with tempfile.TemporaryDirectory() as d:
            raiz = Path(d)
            ov = raiz / "override"
            ov.mkdir()
            (ov / "MISC83.CRE").write_text("")
            k = _K(None, raiz)
            self.assertEqual(m.fichas(k), ["MISC83"])


if __name__ == "__main__":
    unittest.main()
