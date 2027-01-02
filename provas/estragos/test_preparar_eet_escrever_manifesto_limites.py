import hashlib
import tempfile
import unittest
from pathlib import Path
import preparar_eet as pe


class TestEscribirManifesto(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pasta = Path(self.tmp.name)
        self.dados = b"pacote de teste\n" * 100
        self.sha = hashlib.sha256(self.dados).hexdigest()

    def tearDown(self):
        self.tmp.cleanup()

    def test_manifesto_mostra_sha_do_github_quando_nao_e_nosso(self):
        """Prova que linha 138 está correta: quando sha_fonte != 'nosso', mostra 'SHA do GitHub'."""
        pacotes = [{
            "nome": "test.zip",
            "versao": "teste 1.0",
            "url": "https://github.com/test/test.zip",
            "sha256": self.sha,
            "tamanho": len(self.dados)
        }]
        (self.pasta / "test.zip").write_bytes(self.dados)
        pe.escrever_manifesto(self.pasta, pacotes)
        texto = (self.pasta / pe.MANIFESTO).read_text()
        self.assertIn("SHA do GitHub", texto)
        self.assertIn(self.sha, texto)

    def test_manifesto_mostra_sha_nosso_quando_sha_fonte_e_nosso(self):
        """Prova que linha 138 está correta: quando sha_fonte == 'nosso', mostra 'SHA nosso (GitHub nao publica)'."""
        pacotes = [{
            "nome": "test.zip",
            "versao": "teste 1.0",
            "url": "https://github.com/test/test.zip",
            "sha256": self.sha,
            "tamanho": len(self.dados),
            "sha_fonte": "nosso"
        }]
        (self.pasta / "test.zip").write_bytes(self.dados)
        pe.escrever_manifesto(self.pasta, pacotes)
        texto = (self.pasta / pe.MANIFESTO).read_text()
        self.assertIn("SHA nosso (GitHub nao publica)", texto)
        self.assertIn(self.sha, texto)


if __name__ == "__main__":
    unittest.main()
