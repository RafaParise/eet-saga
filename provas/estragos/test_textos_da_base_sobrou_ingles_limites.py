import unittest

import textos_da_base as m


class TestSobrouInglesEstragos(unittest.TestCase):
    def test_estrago_limite_tres(self):
        """en >= 3 virou en > 3: 'the and of' tem en=3, pt=0."""
        self.assertTrue(m.sobrou_ingles("the and of"))

    def test_estrago_fator_tres(self):
        """en > 2*pt virou en > 3*pt: 'the and of de' tem en=3, pt=1."""
        self.assertTrue(m.sobrou_ingles("the and of de"))

    def test_estrago_ou(self):
        """and virou or: 'the and of de que' tem en=3, pt=2."""
        self.assertFalse(m.sobrou_ingles("the and of de que"))


if __name__ == "__main__":
    unittest.main()
