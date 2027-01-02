import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lacos_da_espera as l


class TestEstragos(unittest.TestCase):
    def test_estrago_linha_76_detecta_gatilho_false_nao_true(self):
        """Prova que linha 76 com 'and' deixa passar estragos: gatilho False() não é True()."""
        # Gatilho é False() (contém False() mas não é igual a "True()")
        # Com 'or': re.search encontra False() → continue → não é laco
        # Com 'and': False() and g=="True()" é False → não continua → é laco
        D2 = '''BEGIN ~TESTEJ~
IF ~False()~ THEN BEGIN 0
  SAY #1
  IF ~~ THEN REPLY #2 GOTO 1
~ GOTO 1
END

IF ~~ THEN BEGIN 1
  SAY #2
  IF ~~ THEN DO ~LeaveParty()~
EscapeArea()
~ EXIT
END
'''
        t2 = tempfile.TemporaryDirectory()
        (Path(t2.name) / "TESTEJ.d").write_text(D2)
        d2 = l.Dialogos(t2.name)
        lacos, soltas = l.conferir(d2, [("TESTEJ", "1")])
        # TESTEJ:1 não é laco porque o gatilho False() impede a continuação
        self.assertEqual(lacos, {})
        t2.cleanup()


if __name__ == "__main__":
    unittest.main()
