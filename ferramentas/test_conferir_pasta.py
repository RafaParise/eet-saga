"""Testes do conferir_pasta.py numa pasta falsa (nenhum arquivo do jogo). Rodar: python3 -m unittest -q (em ferramentas/)."""
import io
import pathlib
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import conferir_pasta as cp  # noqa: E402


class TesteConferirPasta(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = pathlib.Path(self.tmp.name)
        self.jogo = self.raiz / "jogo"
        (self.jogo / "data").mkdir(parents=True)
        (self.jogo / "data" / "a.bif").write_bytes(b"BIFF" + b"\1" * 100)
        (self.jogo / "marcador.txt").write_bytes(b"")                    # 0 byte de propósito (mods): não é problema

    def tearDown(self):
        self.tmp.cleanup()

    def rodar(self, *args):
        with redirect_stdout(io.StringIO()) as saida:
            r = cp.principal([str(self.jogo), *args])
        return r, saida.getvalue()

    def test_pasta_boa_grava_manifesto_e_compara_igual(self):
        m = self.raiz / "m.txt"
        self.assertEqual(self.rodar("--manifesto", str(m))[0], 0)
        r, saida = self.rodar("--comparar", str(m))
        self.assertEqual(r, 0)
        self.assertIn("0 diferença", saida)
        self.assertIn("1 de 0 byte", saida)

    def test_zerado_e_sobra_de_copia(self):
        (self.jogo / "data" / "b.bif").write_bytes(b"\0" * 5000)
        (self.jogo / "data" / "c.bif.part").write_bytes(b"x")
        r, saida = self.rodar()
        self.assertEqual(r, 1)
        self.assertIn("ZERADO", saida)
        self.assertIn("SOBRA", saida)

    def test_comparar_acha_falta_novo_e_mudou(self):
        m = self.raiz / "m.txt"
        self.rodar("--manifesto", str(m))
        (self.jogo / "data" / "a.bif").write_bytes(b"BIFF" + b"\2" * 100)   # mesmo tamanho, conteúdo outro
        (self.jogo / "marcador.txt").unlink()
        (self.jogo / "novo.txt").write_text("x")
        r, saida = self.rodar("--comparar", str(m))
        self.assertEqual(r, 1)
        for tipo in ("MUDOU", "FALTA", "NOVO"):
            self.assertIn(tipo, saida)

    def test_prefixo_compara_so_um_pedaco_do_manifesto(self):
        m = self.raiz / "m.txt"
        tabela, _ = cp.varrer(self.jogo)
        cp.gravar({f"jogo/{k}": v for k, v in tabela.items()} | {"outro/x": (1, "ab")}, m)
        self.assertEqual(self.rodar("--comparar", str(m), "--prefixo", "jogo")[0], 0)


if __name__ == "__main__":
    unittest.main()
