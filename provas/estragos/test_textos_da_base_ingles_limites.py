import unittest
import textos_da_base as m


class TestInglesEstragoLinha24(unittest.TestCase):
    def test_ingles_rejeita_mistura_ingles_e_portugues(self):
        # Linha 24: 'and' virou 'or'. 'the que' tem ingles e portugues.
        # Certa: tem ingles AND nao tem portugues = True and not True = False.
        # Estragada: tem ingles OR nao tem portugues = True or False = True.
        self.assertFalse(m.ingles("the que"))

    def test_ingles_aceita_apenas_ingles(self):
        self.assertTrue(m.ingles("the sword"))


if __name__ == "__main__":
    unittest.main()
