import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fichas_wiki as W  # noqa: E402


class TestCaixas(unittest.TestCase):
    def test_caixas_nao_funde_campos_apos_chave_aninhada(self):
        w = "{{infobox\n|a = {{x|y}}|b = z\n}}"
        self.assertEqual(W.caixas(w), [{"a": "{{x|y}}", "b": "z"}])

    def test_caixas_nao_pula_caractere_apos_fechar_chave_aninhada(self):
        w = "{{infobox\n|a = {{x}}|b = z\n}}"
        self.assertEqual(W.caixas(w), [{"a": "{{x}}", "b": "z"}])


if __name__ == "__main__":
    unittest.main()
