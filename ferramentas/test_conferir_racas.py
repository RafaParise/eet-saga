import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_racas as R  # noqa: E402


class Testes(unittest.TestCase):
    def test_acha_proibicao_e_lista_menor(self):
        self.assertEqual(R.proibidas({"BARD": {"ELF": "0", "HUMAN": "1"}, "MONK": {"ELF": "1"}}), [("BARD", "ELF")])
        self.assertEqual(R.desiguais({"MAGE": {"GNOME": {"A"}, "HUMAN": {"A", "B"}}, "BARD": {"ELF": set(), "HUMAN": set()}}), [("MAGE", "GNOME", ["B"])])


if __name__ == "__main__":
    unittest.main()
