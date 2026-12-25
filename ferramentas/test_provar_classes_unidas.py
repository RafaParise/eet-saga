import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_classes_unidas as U  # noqa: E402


class Testes(unittest.TestCase):
    def test_roteiro_bate_com_as_fases(self):
        fs, ps = U.fases(), U.passos()
        achar = next(i for i, x in enumerate(fs, 1) if "gameSaves.files" in x[1])
        self.assertLess(ps.index(f"log:UVREF.fase.{achar}[.]"), ps.index("foto:lista"))
        self.assertIn("LoadGame(uvSave)", fs[achar][1])
        self.assertEqual([x for x in ps if x.startswith("log:UVREF")][-1], f"log:UVREF.fase.{len(fs) - 1}[.]")

    def test_so_um_nivel_de_cada_vez(self):
        self.assertTrue(90000 < U.XP < 135000 <= U.XP + U.GANHO1 < 250000)        # mago 8 > 9
        self.assertTrue(250000 <= (2 * (U.XP + U.GANHO1) + U.GANHO2) // 2 < 375000)  # guerreiro 9 e mago 10


if __name__ == "__main__":
    unittest.main()
