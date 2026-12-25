import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_fimdovale as P  # noqa: E402


class Testes(unittest.TestCase):
    def test_comparar(self):
        bom = "".join(f"UVREF {m}=1\n" for _, m in P.SALAS)
        self.assertEqual(P.comparar(bom), [])
        self.assertEqual(len(P.comparar("UVREF UVFIM1=1\nUVREF UVFIM2=0\n")), 2)
        self.assertEqual(len(P.comparar(bom + "m_sGlobalName=UVFIM1,m_nValue=1\n" * 2)), 1)


if __name__ == "__main__":
    unittest.main()
