import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af


class TestKitDaComK0x4000(unittest.TestCase):
    """Testa que kit_da retorna (0x4000, 0) quando k == 0x4000."""

    def test_kit_0x4000_deve_retornar_tupla_com_zero(self):
        """Com k=0x4000, codigo correto retorna (0x4000, 0); bugado retorna (0x4000, 0x4000)."""
        f = {"kit": 0x40000000}  # byte swap faz k = 0x4000
        result = af.kit_da(f)
        self.assertEqual(result, (0x4000, 0))


if __name__ == "__main__":
    unittest.main()
