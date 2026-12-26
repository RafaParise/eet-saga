import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_druida as d  # noqa: E402

CERTO = [[g] for _, g in d.FORMAS] + [[]]


class Formas(unittest.TestCase):
    def test_certo(self):
        self.assertEqual(d.conferir_formas(CERTO), [])

    def test_presa_dobrada_ou_faltando(self):
        self.assertIn("SPINHUM", d.conferir_formas(CERTO[:-1] + [["UVFWW"]])[0])
        self.assertIn("CDIDRPB", d.conferir_formas([CERTO[0], ["BRBRP", "CDIA481"], *CERTO[2:]])[0])
        self.assertIn("SPCL611", d.conferir_formas([[], *CERTO[1:]])[0])

    def test_ordem_pelo_relogio(self):
        g = [b"GAMEV2.0" + n.to_bytes(4, "little") for n in (30, 10, 20, 30)]
        self.assertEqual(d.em_ordem(g), [g[1], g[2], g[0]])


if __name__ == "__main__":
    unittest.main()
