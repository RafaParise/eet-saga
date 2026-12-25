import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import igualar_copia as I


class Testes(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.j, self.c = Path(t.name) / "eet", Path(t.name) / "_prova-final-x"
        for d in (self.j, self.c):
            (d / "override").mkdir(parents=True)
            for n, x in (("a", "1"), ("override/ui.menu", "menu")):
                (d / n).write_text(x)
                os.utime(d / n, (1000, 1000))

    def roda(self, *a):
        with redirect_stdout(io.StringIO()):
            return I.main([str(x) for x in a], reflink="auto")

    def test_simula_e_depois_iguala(self):
        (self.j / "novo").write_text("n")
        (self.c / "sobra").write_text("s")
        (self.c / "override/ui.menu").write_text("nemu")  # mesmo tamanho e data, outro texto
        os.utime(self.c / "override/ui.menu", (1000, 1000))
        self.assertEqual(I.diferencas(self.j, self.c), (["novo", "override/ui.menu"], ["sobra"]))
        self.assertEqual(self.roda(self.j, self.c), 0)
        self.assertTrue((self.c / "sobra").exists())
        self.assertEqual(self.roda(self.j, self.c, "--aplicar"), 0)
        self.assertEqual(I.diferencas(self.j, self.c), ([], []))

    def test_recusa_mexer_no_jogo(self):
        self.assertEqual(self.roda(self.c, self.j, "--aplicar"), 2)


if __name__ == "__main__":
    unittest.main()
