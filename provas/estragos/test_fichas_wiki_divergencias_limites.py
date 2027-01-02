import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fichas_wiki as W  # noqa: E402


class TestDivergenciasKit(unittest.TestCase):
    def test_kit_versao_com_class_sem_kit_reporta_divergencia(self):
        """Estragos 1: 'or' -> 'and' faz versao com class mas sem kit sair da fonte, deixando passar."""
        g = {"kit": "berserker"}
        versoes = [{"class": "Fighter"}]  # tem class, nao tem kit
        self.assertEqual(W.divergencias(g, versoes, campos=("kit",)), [("kit", "berserker", [""])])

    def test_kit_versao_sem_class_nem_kit_nao_reporta_divergencia(self):
        """Estragos 2: 'class' in v -> 'class' not in v faz versao sem class nem kit entrar na fonte, reportando falso."""
        g = {"kit": "berserker"}
        versoes = [{"race": "human"}]  # nao tem class, nao tem kit
        self.assertEqual(W.divergencias(g, versoes, campos=("kit",)), [])


if __name__ == "__main__":
    unittest.main()
