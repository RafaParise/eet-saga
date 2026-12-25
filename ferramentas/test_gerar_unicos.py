import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_unicos as G  # noqa: E402


class Testes(unittest.TestCase):
    def test_generico_repete(self):
        for n in ("Greataxe +3", "Braçais de Defesa CA 5", "Heavy Crossbow +4"):
            self.assertTrue(G.GENERICO.search(n), n)
        for n in ("Espada de Balduran", "Throwing Hammer of Thunder +2", "Defensor de Easthaven +2"):
            self.assertFalse(G.GENERICO.search(n), n)

    def test_baf(self):
        t = G.baf([("Trevo", ["bdbelt01"], {"lojaa": ["bdbelt01"], "lojab": ["bdbelt01"]})])
        self.assertEqual(t.count("RemoveStoreItem"), 2)
        self.assertEqual(G.tratados(t), {"bdbelt01"})
        self.assertTrue(t.rstrip().endswith("END") and t.index("SetGlobalTimer") > t.index("uv_ja_bdbelt01"))


if __name__ == "__main__":
    unittest.main()
