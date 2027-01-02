"""test_novo.py - prova que pega o estrago na função tempo"""
import unittest

import magias_livro as m


class TestTempo(unittest.TestCase):
    def test_tempo_digito_unico_retorna_inteiro(self):
        """tempo('1') deve retornar 1; estrago m[2] levanta IndexError"""
        self.assertEqual(m.tempo("1"), 1)
        self.assertEqual(m.tempo("5"), 5)
        self.assertEqual(m.tempo(" 3 "), 3)
        self.assertEqual(m.tempo(".7."), 7)

    def test_tempo_nao_digito_retorna_none(self):
        """entradas que não casam o regex retornam None em ambas as versões"""
        self.assertIsNone(m.tempo("1 rd."))
        self.assertIsNone(m.tempo(""))
        self.assertIsNone(m.tempo("uma rodada"))
        self.assertIsNone(m.tempo("12"))


if __name__ == "__main__":
    unittest.main()
