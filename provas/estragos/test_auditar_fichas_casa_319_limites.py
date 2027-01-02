import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af


def ficha_base(**kwargs):
    base = {
        "tend": 0x11,
        "classe": 2,
        "raca": 1,
        "kit": 0x40030000,
        "genero": 1,
        "nome": 50,
        "interno": "koshi",
    }
    base.update(kwargs)
    return base


class Casa319(unittest.TestCase):
    def test_tabela_8_tendencia_ordem_moral(self):
        f = ficha_base(tend=0x11)
        self.assertTrue(af.casa_319(f, 0x11, 8, ""))
        self.assertFalse(af.casa_319(f, 0x22, 8, ""))

    def test_tabela_9_kit(self):
        f = ficha_base(kit=0x40030000)
        self.assertTrue(af.casa_319(f, 0x4003, 9, ""))
        self.assertFalse(af.casa_319(f, 0x4004, 9, ""))

    def test_tabela_10_nome_igual(self):
        f = ficha_base(nome=50)
        self.assertTrue(af.casa_319(f, 50, 10, ""))
        self.assertFalse(af.casa_319(f, 51, 10, ""))

    def test_tabela_11_interno_igual(self):
        f = ficha_base(interno="koshi")
        self.assertTrue(af.casa_319(f, 0, 11, "koshi"))
        self.assertFalse(af.casa_319(f, 0, 11, "outro"))

    def test_tabela_5_classe_grupo_retorna_none(self):
        f = ficha_base(classe=1)
        self.assertIsNone(af.casa_319(f, 999, 5, ""))


if __name__ == "__main__":
    unittest.main()
