import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_musica_eet as cm  # noqa: E402


def rodar(*args):
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        codigo = cm.main(list(args))
    return codigo, saida.getvalue()


class ConsertarMusica(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.bgee = base / "bgee"
        self.eet = base / "eet"
        m = self.bgee / "music"
        for pasta, arqs in {"bf1": ["bf1a1.acm", "bf1b1.acm"], "oldthm": ["oldthma.acm"],
                            "bc1": ["bc1a1.acm"], "theme": ["themea.acm"]}.items():
            (m / pasta).mkdir(parents=True)
            for a in arqs:
                (m / pasta / a).write_bytes(b"ACM " + a.encode())
        e = self.eet / "music"
        e.mkdir(parents=True)
        (self.eet / "chitin.key").write_bytes(b"KEY V1  ")
        (self.eet / "bgee_dir.txt").write_text(str(self.bgee))
        # estado deixado pelo EET: maiuscula e pastas vazias; bc1 do BG2 com musica propria
        for vazia in ["BF3", "oldthm", "BC3"]:
            (e / vazia).mkdir()
        for mus in ["BF3.mus", "oldthm.mus", "BC3.mus", "bc1.mus"]:
            (e / mus).write_text("x")
        (e / "bc1").mkdir()
        (e / "bc1" / "bc1a1.acm").write_bytes(b"BG2 original")
        self.e = e

    def tearDown(self):
        self.tmp.cleanup()

    def foto(self):
        return str(Path(self.tmp.name) / "fotos")

    def test_simulacao_nao_muda_nada(self):
        antes = sorted(str(p) for p in self.e.rglob("*"))
        codigo, saida = rodar("--eet", str(self.eet))
        self.assertEqual(codigo, 0)
        self.assertIn("SIMULACAO", saida)
        self.assertEqual(antes, sorted(str(p) for p in self.e.rglob("*")))

    def test_aplicar_conserta(self):
        codigo, _ = rodar("--eet", str(self.eet), "--aplicar", "--fotos", self.foto())
        self.assertEqual(codigo, 0)
        self.assertTrue((self.e / "bf3.mus").is_file())
        self.assertFalse((self.e / "BF3.mus").exists())
        self.assertEqual((self.e / "bf3" / "bf3a1.acm").read_bytes(), b"ACM bf1a1.acm")
        self.assertTrue((self.e / "bf3" / "bf3b1.acm").is_file())
        self.assertTrue((self.e / "oldthm" / "oldthma.acm").is_file())
        self.assertTrue((self.e / "bc3" / "bc3a1.acm").is_file())
        # THEME -> BGTHEME: pasta ausente no EET, e criada
        self.assertTrue((self.e / "bgtheme" / "bgthemea.acm").is_file())
        # a do BG2 fica intacta
        self.assertEqual((self.e / "bc1" / "bc1a1.acm").read_bytes(), b"BG2 original")
        self.assertEqual(len(list((self.e / "bc1").iterdir())), 1)
        self.assertTrue(any(Path(self.foto()).iterdir()))

    def test_idempotente(self):
        rodar("--eet", str(self.eet), "--aplicar", "--sem-foto")
        codigo, saida = rodar("--eet", str(self.eet), "--aplicar", "--sem-foto")
        self.assertEqual(codigo, 0)
        self.assertIn("nada a fazer", saida)

    def test_desfazer_volta_ao_estado_anterior(self):
        antes = sorted(str(p.relative_to(self.e)) for p in self.e.rglob("*"))
        rodar("--eet", str(self.eet), "--aplicar", "--sem-foto")
        codigo, _ = rodar("--eet", str(self.eet), "--desfazer")
        self.assertEqual(codigo, 0)
        self.assertEqual(antes, sorted(str(p.relative_to(self.e)) for p in self.e.rglob("*")))

    def test_conflito_para_sem_mexer(self):
        (self.e / "bf3").mkdir()
        codigo, saida = rodar("--eet", str(self.eet), "--aplicar", "--sem-foto")
        self.assertEqual(codigo, 2)
        self.assertIn("CONFLITO", saida)
        self.assertTrue((self.e / "BF3.mus").exists())
        self.assertFalse((self.e / "oldthm" / "oldthma.acm").exists())

    def test_pasta_errada(self):
        codigo, _ = rodar("--eet", str(self.bgee))
        self.assertEqual(codigo, 2)


if __name__ == "__main__":
    unittest.main()
