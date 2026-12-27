import collections
import re
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"


class Textos(unittest.TestCase):
    """25/12/2026: duas sessoes usaram @940; vale o ultimo, e a pocao do mago sairia com o texto da Concha Divina"""

    def setUp(self):
        t = re.sub(r"~[^~]*~", "~~", (MOD / "tra/pt_br/setup.tra").read_text(encoding="utf-8"))
        self.numeros = re.findall(r"^@(\d+)\s*=", t, re.M)

    def test_nenhum_numero_repetido(self):
        self.assertEqual([n for n, q in collections.Counter(self.numeros).items() if q > 1], [])

    def test_todo_componente_tem_nome(self):
        nomes = re.findall(r"^BEGIN @(\d+) DESIGNATED", (MOD / "univo_eet.tp2").read_text(encoding="utf-8"), re.M)
        self.assertTrue(nomes)
        self.assertEqual([n for n in nomes if n not in self.numeros], [])

    def test_nenhuma_etiqueta_repetida(self):
        """27/12/2026: o 1960 levava a etiqueta do 780; o WeiDU instalou com aviso e a leva parou"""
        etiquetas = re.findall(r"^BEGIN .*LABEL ~([^~]+)~", (MOD / "univo_eet.tp2").read_text(encoding="utf-8"), re.M)
        self.assertTrue(etiquetas)
        self.assertEqual([n for n, q in collections.Counter(etiquetas).items() if q > 1], [])


if __name__ == "__main__":
    unittest.main()
