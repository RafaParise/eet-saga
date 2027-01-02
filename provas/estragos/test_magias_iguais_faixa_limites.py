import unittest

import magias_iguais as g


class TestFaixaEstragoLinha224(unittest.TestCase):
    """Prova o estrago da linha 224: a == b virou a != b em faixa()."""

    def test_faixa_valores_iguais_retorna_o_valor(self):
        """a == b deve retornar a; o estrago retorna 'a a b'."""
        self.assertEqual(g.faixa("5", "5"), "5")

    def test_faixa_valores_diferentes_sem_barra_retorna_intervalo(self):
        """a != b sem ' / ' deve retornar 'a a b'; o estrago retorna apenas a."""
        self.assertEqual(g.faixa("5", "10"), "5 a 10")


if __name__ == "__main__":
    unittest.main()
