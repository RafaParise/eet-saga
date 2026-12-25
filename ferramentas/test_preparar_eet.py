import contextlib
import hashlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preparar_eet as pe  # noqa: E402


class PrepararEET(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.origem = base / "origem"
        self.origem.mkdir()
        self.destino = base / "downloads"
        dados = b"pacote de teste\n" * 100
        (self.origem / "a.zip").write_bytes(dados)
        self.pacotes = [{"nome": "a.zip", "versao": "teste 1", "url": (self.origem / "a.zip").as_uri(),
                         "sha256": hashlib.sha256(dados).hexdigest(), "tamanho": len(dados)}]

    def tearDown(self):
        self.tmp.cleanup()

    def rodar(self, *args):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            cod = pe.main(list(args) + ["--pasta", str(self.destino)], pacotes=self.pacotes)
        return cod, saida.getvalue()

    def test_simulacao_nao_cria_nada(self):
        cod, out = self.rodar()
        self.assertEqual(cod, 0)
        self.assertIn("SIMULACAO", out)
        self.assertFalse(self.destino.exists())

    def test_aplicar_baixa_confere_e_e_idempotente(self):
        self.assertEqual(self.rodar("--aplicar")[0], 0)
        self.assertTrue((self.destino / "a.zip").is_file())
        self.assertIn("a.zip", (self.destino / pe.MANIFESTO).read_text())
        cod, out = self.rodar("--aplicar")
        self.assertEqual(cod, 0)
        self.assertIn("nada a baixar", out)
        self.assertEqual(self.rodar("--conferir")[0], 0)

    def test_sha_errado_nao_guarda_nada(self):
        self.pacotes[0]["sha256"] = "0" * 64
        cod, _ = self.rodar("--aplicar")
        self.assertEqual(cod, 1)
        self.assertFalse((self.destino / "a.zip").exists())
        self.assertFalse((self.destino / "a.zip.part").exists())

    def test_arquivo_corrompido_e_trocado(self):
        self.rodar("--aplicar")
        (self.destino / "a.zip").write_bytes(b"estragado")
        self.assertEqual(self.rodar("--conferir")[0], 1)
        self.assertEqual(self.rodar("--aplicar")[0], 0)
        self.assertEqual(self.rodar("--conferir")[0], 0)

    def test_desfazer_apaga_so_o_que_e_nosso(self):
        self.rodar("--aplicar")
        (self.destino / "do-rafael.txt").write_text("nao apagar")
        self.assertEqual(self.rodar("--desfazer")[0], 0)
        self.assertFalse((self.destino / "a.zip").exists())
        self.assertTrue((self.destino / "do-rafael.txt").exists())
        (self.destino / "do-rafael.txt").unlink()
        self.rodar("--aplicar")
        self.rodar("--desfazer")
        self.assertFalse(self.destino.exists())

    def test_pacotes_reais_bem_formados(self):
        for p in pe.PACOTES:
            self.assertRegex(p["sha256"], r"^[0-9a-f]{64}$")
            self.assertTrue(p["url"].startswith("https://github.com/"))
            # o arquivo de tag do GitHub (archive/refs/tags/X.zip) nao traz o nome do pacote na URL
            # nem o de COMMIT fixo (archive/<40 hex>.zip, imutavel); esses dois so com SHA nosso
            arquivo_git = "/archive/refs/tags/" in p["url"] or re.search(r"/archive/[0-9a-f]{40}\.zip$", p["url"])
            self.assertTrue(p["url"].endswith(p["nome"]) or arquivo_git, p["nome"])
            if arquivo_git:
                self.assertEqual(p.get("sha_fonte"), "nosso", p["nome"])
            self.assertIn(p.get("sha_fonte", "github"), ("github", "nosso"))
            self.assertGreater(p["tamanho"], 0)
        self.assertEqual(len({p["nome"] for p in pe.PACOTES}), len(pe.PACOTES), "nome repetido")


if __name__ == "__main__":
    unittest.main()
