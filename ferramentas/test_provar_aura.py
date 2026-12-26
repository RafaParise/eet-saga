import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_aura as a  # noqa: E402

PERTO = {a.PALADINO: [], "protagonista": [], **{k: [-1] if x[5] else [] for k, x in a.GENTE.items()}}
LONGE = {k: [] for k in PERTO}


class Aura(unittest.TestCase):
    def test_certo(self):
        self.assertEqual(a.julgar((PERTO, True), (LONGE, True)), [])

    def test_defeitos(self):
        k = f"{a.v.MARCA}"
        self.assertIn("inimigo mau perto", a.julgar(({**PERTO, k + "1": [-1, -1]}, True), (LONGE, True))[0])  # somou
        self.assertIn("inimigo bom perto", a.julgar(({**PERTO, k + "2": [-1]}, True), (LONGE, True))[0])
        self.assertIn("da equipe", a.julgar(({**PERTO, "protagonista": [-1]}, True), (LONGE, True))[0])
        self.assertIn("ficou", a.julgar((PERTO, True), ({**LONGE, k + "1": [-1]}, True))[0])
        self.assertIn("invisibilidade", a.julgar((PERTO, False), (LONGE, True))[0])
        self.assertIn("sumiu", a.julgar((PERTO, True), ({}, True))[0])


if __name__ == "__main__":
    unittest.main()
