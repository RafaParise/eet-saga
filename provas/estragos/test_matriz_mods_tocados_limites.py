import unittest
import tempfile
from pathlib import Path
import matriz_mods as M

class TestTocados(unittest.TestCase):
    def test_mutation_1(self):
        # Linha 88: == vs !=. Com apenas um arquivo que nao eh MAPPINGS.7 nem UNINSTALL.7,
        # == acha nada (conjunto vazio) e != acha esse arquivo (conjunto nao vazio).
        with tempfile.TemporaryDirectory() as t:
            pasta = Path(t)
            (pasta / "leia-me.txt").write_text("override/naodeve.cre\n")
            res = M.tocados(pasta, 7)
            self.assertEqual(res, set())

    def test_mutation_2(self):
        # Linha 93: split("/", 1) vs split("/", 2). Com caminho com duas barras,
        # split("/", 1)[1] devolve "subdir/file.cre" e split("/", 2)[1] devolve "subdir".
        with tempfile.TemporaryDirectory() as t:
            pasta = Path(t)
            (pasta / "MAPPINGS.7").write_text("override/subdir/file.cre\n")
            res = M.tocados(pasta, 7)
            self.assertEqual(res, {"subdir/file.cre"})

if __name__ == "__main__":
    unittest.main()
