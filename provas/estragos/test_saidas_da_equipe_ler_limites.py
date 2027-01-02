import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import saidas_da_equipe as s

D_IF = '''BEGIN ~X~

IF ~InParty("Minsc")~ THEN BEGIN 1
  SAY #1 /* ~Adeus.~ */
  IF ~InParty("Minsc")~ THEN DO ~LeaveParty()~ EXIT
END
'''

D_MAIS = '''BEGIN ~X~

IF ~~ THEN BEGIN 1
  SAY #1 /* ~Oi.~ */
  ++ DO ~LeaveParty()~ EXIT
END
'''


class SaidasMutantes(unittest.TestCase):
    def test_cond_pega_gatilho_da_transicao_com_if(self):
        r = list(s.ler(D_IF, "X"))
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]["cond"], 'InParty("Minsc")')

    def test_cond_nao_copia_acoes_da_transicao_mais(self):
        r = list(s.ler(D_MAIS, "X"))
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]["cond"], "")


if __name__ == "__main__":
    unittest.main()
