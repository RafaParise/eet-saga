import unittest

import itens_sem_espaco as m


class _ChaveFalsa:
    """k.minimo com pega(n, t) que devolve bytes nao vazios."""

    def pega(self, n, t):
        return b"chave"


class TestPegaEstragoOr(unittest.TestCase):
    """Prova o estrago da linha 73: 'or b\"\"' virou 'and b\"\"'."""

    def test_pega_devolve_o_que_a_chave_retorna_em_vez_de_esvaziar(self):
        k = _ChaveFalsa()
        self.assertEqual(m.pega(k, "n", "t"), b"chave")


if __name__ == "__main__":
    unittest.main()
