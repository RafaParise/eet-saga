"""Testes que expõem os estragos em matriz_mods.medir."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matriz_mods as M  # noqa: E402


class Falso:
    def __init__(self, d):
        self.d = d

    def nomes(self, e):
        return sorted(n for n, x in self.d if x == e)

    def ler(self, n, e):
        return self.d.get((n, e), b"")


JOGO = Falso({
    ("bg0100", "are"): b"\0GORION\0\0id1000\0",
    ("id1000", "are"): b"\0hrothgar\0",
    ("gorion", "cre"): b"\0gordlg\0espada\0",
    ("gordlg", "dlg"): b"",
    ("espada", "itm"): b"\0hrothgar\0",
    ("hrothgar", "cre"): b"",
    ("solto", "bcs"): b"",
})


class TestMedir(unittest.TestCase):
    """Cada test_ prova um estrago do arquivo de estragos."""

    def test_1_grupo_regex_inexistente(self):
        with tempfile.TemporaryDirectory() as t:
            jogo = Path(t)
            (jogo / "WeiDU.log").write_text("~MOD/SETUP-MOD.TP2~ #0 #1 // Teste\n")
            (jogo / "MOD").mkdir(parents=True)
            (jogo / "MOD/SETUP-MOD.TP2").write_text("BACKUP ~mod/backup/~\n")
            (jogo / "mod/backup/1").mkdir(parents=True)
            (jogo / "mod/backup/1/MAPPINGS.1").write_text("override/gorion.cre\tmod/backup/1/gorion.cre\n")
            linhas = M.medir(jogo, JOGO)
            self.assertEqual(len(linhas), 1)
            self.assertEqual(linhas[0]["mod"], "MOD")

    def test_2_condicao_and_em_vez_de_or(self):
        with tempfile.TemporaryDirectory() as t:
            jogo = Path(t)
            (jogo / "WeiDU.log").write_text("~FANTASMA/SETUP-FANTASMA.TP2~ #0 #1 // Fantasma\n")
            # Sem .tp2 nem pasta BACKUP -> pasta_do_registro devolve None
            linhas = M.medir(jogo, JOGO)
            self.assertEqual(len(linhas), 1)
            self.assertEqual(linhas[0]["mod"], "FANTASMA")
            self.assertEqual(linhas[0]["arquivos"], None)
            self.assertEqual(set(linhas[0]["cel"].values()), {"?"})


if __name__ == "__main__":
    unittest.main()
