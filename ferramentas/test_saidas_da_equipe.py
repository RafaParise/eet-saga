import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import saidas_da_equipe as s

D = '''BEGIN ~XJ~

IF ~HappinessLT(Myself,-290)~ THEN BEGIN 4 // from:
  SAY #1 /* ~Adeus.~ */
  IF ~~ THEN DO ~LeaveParty()
EscapeArea()~ EXIT
END

IF ~~ THEN BEGIN 5 // from: 4.0
  SAY #2 /* ~Lute!~ */
  IF ~InParty("Minsc")~ THEN REPLY #3 /* ~Nao.~ */ DO ~SetGlobal("A","GLOBAL",1)~ GOTO 4
  IF ~~ THEN REPLY #4 /* ~Sim.~ */ DO ~ActionOverride("Minsc",LeaveParty())
LeaveParty()
Enemy()~ EXIT
END
'''


class Saidas(unittest.TestCase):
    def test_ler(self):
        r = list(s.ler(D, "XJ"))
        self.assertEqual([(x["estado"], x["trans"], x["quem"], x["classe"]) for x in r],
                         [("4", 0, None, "vai-embora"), ("5", 1, "Minsc", "inimigo"), ("5", 1, None, "inimigo")])
        self.assertEqual(r[0]["gatilho"], "HappinessLT(Myself,-290)")

    def test_cabecalho_com_peso_e_comentario(self):
        d = D + """
IF WEIGHT #8 /* Triggers after states #: 4 117 even though they appear after this state */
~  Global("X","GLOBAL",1)
~ THEN BEGIN 6 // from:
  SAY #5 /* ~Fui.~ */
  IF ~~ THEN DO ~LeaveParty()
EscapeArea()
~ EXIT
END
"""
        self.assertEqual([x["estado"] for x in s.ler(d, "XJ")], ["4", "5", "5", "6"])

    def test_classes(self):
        for acoes, c in (('LeaveParty() EscapeAreaMove("AR0406",1,2,S)', "volta"), ("LeaveParty() DestroySelf()", "some"),
                         ("LeaveParty() EscapeArea()", "vai-embora"), ("LeaveParty()", "espera"),
                         ("LeaveParty() Kill(Myself)", "morre"), ('LeaveParty() StartCutScene("X")', "cena")):
            self.assertEqual(s.classe(acoes), c, acoes)


if __name__ == "__main__":
    unittest.main()
