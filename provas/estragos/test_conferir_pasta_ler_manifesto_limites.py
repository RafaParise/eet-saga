"""Teste que reprova estragos em ler_manifesto."""
import tempfile
import unittest
from pathlib import Path

import conferir_pasta as cp


class TesteMutanteLerManifesto(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_ler_manifesto_trata_caminho_com_dois_espacos(self):
        """Se o caminho tem '  ' (dois espaços), split maxsplit=2 funciona, maxsplit=3 falha."""
        m = self.raiz / "manifesto.txt"
        # Linha com caminho contendo dois espaços: "arquivo  com  espacos"
        # Formato: SHA256  TAMANHO  CAMINHO
        m.write_text("abc123  100  arquivo  com  espacos.txt\n", encoding="utf-8")
        resultado = cp.ler_manifesto(m)
        self.assertIn("arquivo  com  espacos.txt", resultado)
        self.assertEqual(resultado["arquivo  com  espacos.txt"], (100, "abc123"))


if __name__ == "__main__":
    unittest.main()
