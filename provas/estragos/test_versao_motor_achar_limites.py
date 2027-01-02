"""Prova que achar() devolve só os executáveis do motor (não o resto da pasta)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import versao_motor  # noqa: E402


class TestAcharMotor(unittest.TestCase):
    def test_achar_devolve_apenas_o_executavel_do_motor(self):
        with tempfile.TemporaryDirectory() as d:
            alvo = Path(d) / "BaldursGate"
            alvo.write_text("x")
            Path(d, "leia-me.txt").write_text("x")
            resultado = list(versao_motor.achar(d))
            self.assertEqual(resultado, [str(alvo)])


if __name__ == "__main__":
    unittest.main()
