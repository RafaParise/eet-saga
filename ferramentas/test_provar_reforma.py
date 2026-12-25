import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo  # noqa: E402
import provar_reforma as P  # noqa: E402


class Testes(unittest.TestCase):
    def test_passos_validos(self):
        n = len(P.fases())
        passos = P.passos(n)
        [foto_jogo.ler_passo(p) for p in passos]
        self.assertIn(f"log:UVREF.fase.{n - 1}[.]", passos)
        self.assertIn("LoadGame", P.fases()[13][1])  # a foto "recarregou" espera a fase 14
        self.assertLessEqual(len(P.LUA.split(".")[0]), 8)

    def test_gancho_entra_uma_vez_e_recusa_menu_estranho(self):
        m = "\n".join(f"menu\n{{\n\t{g}\n\talign left top\n\tlabel\n\t{{\n\t}}\n}}" for g in P.GANCHOS)
        r = P.gancho(m)
        self.assertEqual(r.count("uvTick()"), 1)
        self.assertLess(r.index("align left"), r.index("uvTick()"))
        with self.assertRaises(AssertionError):
            P.gancho("nada")


if __name__ == "__main__":
    unittest.main()
