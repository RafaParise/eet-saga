import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_versao_dele as C  # noqa: E402


class Testes(unittest.TestCase):
    def test_julgar(self):
        dele = C.ler("~SETUP-SCS.TP2~ #0 #10 // a\n~bg1ub\\bg1ub.tp2~ #0 #0 // b\n~CDTWEAKS/SETUP-CDTWEAKS.TP2~ #0 #110 // c\n~X/X.TP2~ #0 #1 // d\n// ~Y.TP2~ #0 #1 // e\n")
        self.assertEqual(len(dele), 4)
        final, origem = {("scs", 10): ""}, {("bg1ub", 0): ""}
        self.assertEqual([x[4] for x in C.julgar(dele, final, origem, lambda _: True)], [False, False, False, True])
        self.assertTrue(C.julgar(dele, final, origem, lambda _: False)[1][4])  # registro sem as criaturas no jogo nao vale


if __name__ == "__main__":
    unittest.main()
