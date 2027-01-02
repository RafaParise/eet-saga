import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vozes_iwd2 as W


class Testes(unittest.TestCase):
    def test_tra_numera_primeira_fala_em_1000(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            (r / "mk_01.wav").write_bytes(b"x")
            plano = [("I2MMONK", True, [(1, "I2V0001", r / "mk_01.wav", "HoW_Male_1__01")])]
            falas_de = {"pt_BR": {"HoW_Male_1__01": "ola"}, "en_US": {"HoW_Male_1__01": "hi"}}
            resultado = W.tra(plano, falas_de, "pt_BR")
            self.assertIn("@1000 = ~~~~~ola~~~~~ [I2V0001]", resultado)


if __name__ == "__main__":
    unittest.main()
