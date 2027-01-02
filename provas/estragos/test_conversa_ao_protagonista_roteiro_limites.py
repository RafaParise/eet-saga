"""test_novo.py - prova que pega os estragos no módulo alvo"""
import unittest

import conversa_ao_protagonista as c

PC = '2 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'
VISTO = '0 0 0 0 0 0 0 1 18 0 0 0 ""OB\n'


def ac(n, alvo):
    return f'AC\n{n}OB\n{c.NADA}OB\n{alvo}OB\n{c.NADA}0 0 0 0 0"" "" AC\n'


def bl(ve=PC, *acoes):
    return f'CR\nCO\nTR\n16412 0 0 0 0 "" "" OB\n{ve}TR\nCO\nRS\nRE\n100{"".join(acoes)}RE\nRS\nCR\n'


class TestRoteiroEstragos(unittest.TestCase):
    """Testes que passam com o código certo e reprovam com os estragos."""

    def test_estrago_linha_92_i_menor_1_retorna_early(self):
        """
        Estrago linha 92: 'if i < 0:' vira 'if i < 1:'.
        Entrada: roteiro que COMEÇA com 'CR\\nCO\\n' (i == 0).
        Código certo: processa blocos normalmente (i=0 não é < 0).
        Código estragado: retorna early com (d, 1) porque 0 < 1.
        """
        # Roteiro SEM 'SC\\n' no início, começa direto com 'CR\\nCO\\n'
        # Isso faz i = d.find("CR\\nCO\\n") == 0
        roteiro_sem_sc = bl(PC, ac(198, PC))  # um bloco que gera cópia
        # Verifica que o find retorna 0
        self.assertEqual(roteiro_sem_sc.find("CR\nCO\n"), 0)

        novo, n = c.roteiro(roteiro_sem_sc)
        # Código certo: processa o bloco, gera 1 cópia
        self.assertEqual(n, 1)
        # A cópia deve ter a marca e Player1
        self.assertIn(c.MARCA, novo)
        self.assertIn(c.P1, novo)
        # O original fica embaixo
        self.assertTrue(novo.endswith(roteiro_sem_sc))

    def test_estrago_linha_93_retorna_1_em_vez_de_0(self):
        """
        Estrago linha 93: 'return d, 0' vira 'return d, 1'.
        Entrada: roteiro SEM nenhum 'CR\\nCO\\n' (i == -1).
        Código certo: retorna (d, 0).
        Código estragado: retorna (d, 1).
        """
        # Roteiro só com SC, sem blocos CR\\nCO\\n
        roteiro_vazio = "SC\nSC\n"
        self.assertEqual(roteiro_vazio.find("CR\nCO\n"), -1)

        novo, n = c.roteiro(roteiro_vazio)
        # Código certo: retorna o mesmo roteiro com 0 cópias
        self.assertEqual(n, 0)
        self.assertEqual(novo, roteiro_vazio)


if __name__ == "__main__":
    unittest.main()
