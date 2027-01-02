#!/usr/bin/env python3
"""Prova que baf() so gera blocos de roteiro para pares povo x vitima que tem fala."""
import unittest

import preconceito as p

_tabela_original = p.tabela


def _blocos_roteiro():
    return [b for b in p.baf().split("\nEND\n") if "IF\n" in b]


class BafSempreTemFala(unittest.TestCase):
    def test_baf_so_gera_blocos_com_pelo_menos_uma_fala(self):
        blocos = _blocos_roteiro()
        self.assertGreater(len(blocos), 0, "baf() nao gerou nenhum bloco de roteiro")
        for bloco in blocos:
            self.assertIn("DisplayStringHead", bloco)

    def test_baf_nao_pula_par_unico_que_tem_fala(self):
        """Onde com um so par: baf() deve gerar bloco para ele (linha 181 usa ==)."""
        p.tabela = lambda: ({('humano', 'drow', 'comum'): [9000]}, ["fala teste"])
        try:
            blocos = _blocos_roteiro()
            self.assertGreater(len(blocos), 0, "baf() pulou par que tem fala")
        finally:
            p.tabela = _tabela_original


if __name__ == "__main__":
    unittest.main()
