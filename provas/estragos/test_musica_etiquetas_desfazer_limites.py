"""Prova de mutante para a funcao desfazer."""
import json
import tempfile
import unittest
from pathlib import Path

import musica_etiquetas


class DesfazerNaoMexeJaConsertado(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.eet = Path(self.tmp.name)
        self.m = self.eet / "music"
        self.m.mkdir()

    def test_desfazer_ignora_etiqueta_ja_maiuscula(self):
        # "END" ja esta maiuscula na posicao 5: nada a desfazer, retorno 0
        dados = b"01234END6789"
        (self.m / "bp4.mus").write_bytes(dados)
        reg = self.eet / "music" / ".etiquetas.json"
        reg.write_text(json.dumps({"bp4.mus": [[5, "END"]]}))
        self.assertEqual(musica_etiquetas.desfazer(self.eet), 0)
        self.assertEqual((self.m / "bp4.mus").read_bytes(), dados)
        self.assertFalse(reg.exists())


if __name__ == "__main__":
    unittest.main()
