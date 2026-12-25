import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lacos_da_espera as l

D = '''BEGIN ~TESTEJ~

IF ~  GlobalTimerExpired("Prazo","GLOBAL")
Global("Missao","GLOBAL",1)
~ THEN BEGIN 0 // from:
  SAY #1 /* ~Cansei.~ */
  IF ~~ THEN REPLY #2 /* ~Va.~ */ GOTO 1
  IF ~~ THEN REPLY #3 /* ~Espere.~ */ DO ~SetGlobal("Missao","GLOBAL",2)
~ GOTO 2
END

IF ~~ THEN BEGIN 1 // from: 0.0
  SAY #4 /* ~Adeus.~ */
  IF ~~ THEN DO ~LeaveParty()
EscapeArea()
~ EXIT
END

IF ~~ THEN BEGIN 2 // from: 0.1
  SAY #5 /* ~Adeus mesmo assim.~ */
  IF ~~ THEN DO ~LeaveParty()
EscapeArea()
~ EXIT
END

IF ~~ THEN BEGIN 3 // from:
  SAY #6 /* ~Adeus.~ */
  IF ~~ THEN DO ~LeaveParty()
EscapeArea()
~ EXIT
END
'''


class Lacos(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        (Path(self.t.name) / "TESTEJ.d").write_text(D)
        self.d = l.Dialogos(self.t.name)

    def tearDown(self):
        self.t.cleanup()

    def test_acha_o_laco_so_no_caminho_que_nao_muda_o_gatilho(self):
        lacos, soltas = l.conferir(self.d, [("TESTEJ", "1"), ("TESTEJ", "2"), ("TESTEJ", "3")])
        self.assertEqual(list(lacos), ["TESTEJ:1"])
        self.assertEqual(soltas, ["TESTEJ:3"])

    def test_acao_a_mais_fecha_o_laco(self):
        self.assertEqual(l.conferir(self.d, [("TESTEJ", "1")], {"TESTEJ:1": 'SetGlobal("Missao","GLOBAL",9)'})[0], {})


if __name__ == "__main__":
    unittest.main()
