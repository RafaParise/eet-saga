"""Provas dos estragos de texto_md."""
import sys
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


JOGO = Falso({("bg0100", "are"): b"\0GORION\0\0id1000\0", ("id1000", "are"): b"\0hrothgar\0", ("gorion", "cre"): b"\0gordlg\0espada\0",
              ("gordlg", "dlg"): b"", ("espada", "itm"): b"\0hrothgar\0", ("hrothgar", "cre"): b"", ("solto", "bcs"): b""})


def _linha(mod="MOD", comp=7, nome="x", cel=None):
    if cel is None:
        cel = {j: "regra" for j in M.JOGOS}
    return {"mod": mod, "comp": comp, "nome": nome, "arquivos": 1, "cel": cel}


class Testes(unittest.TestCase):
    def test_estraga_linha_169_muda_celula_valor_normal(self):
        # certa: v in ("-", "?") -> "3" pula o bloco; estragada: v not in (...) -> "3" entra e vira " [1]"
        linhas = [_linha(cel={"BG1": "3", "BP": "regra", "BG2": "regra", "SoD": "regra", "ToB": "regra", "IWD1": "regra", "IWD2": "regra"})]
        motivos = {"MOD": {"BG1": ""}}
        md = M.texto_md(linhas, motivos)
        self.assertIn("| 3 |", md)
        self.assertNotIn(" [1]", md)

    def test_estraga_linha_176_numera_notas_desde_2(self):
        # certa: enumerate(notas, 1); estragada: enumerate(notas, 2)
        linhas = [_linha(cel={"BG1": "-", "BP": "regra", "BG2": "regra", "SoD": "regra", "ToB": "regra", "IWD1": "regra", "IWD2": "regra"})]
        motivos = {"MOD": {"BG1": "impossivel: x"}}
        md = M.texto_md(linhas, motivos)
        self.assertIn("1. impossivel: x", md)
        self.assertNotIn("2. impossivel: x", md)


if __name__ == "__main__":
    unittest.main()
