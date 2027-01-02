"""test_novo.py - prova que a_vista detecta cada estrago na linha 49"""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conversa_ao_protagonista as c  # noqa: E402


def cond(numeros):
    return f'TR\n16412 0 0 0 0 "" "" OB\n{" ".join(str(x) for x in numeros)}TR\n'


class TestEstragos(unittest.TestCase):
    def test_estrago_1_slice_ate_13_pega_o_21_no_indice_12(self):
        """o[0] == 1 (fora da tupla) e o[12] == 21: certa retorna VE (21 nao esta em o[7:12]), estragada retorna ''"""
        numeros = [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 21]
        self.assertEqual(c.a_vista(cond(numeros), ""), c.VE)

    def test_estrago_2_not_in_inverte_o_resultado(self):
        """o[7] == 21: certa retorna '', estragada retorna VE"""
        numeros = [0, 0, 0, 0, 0, 0, 0, 21, 0, 0, 0, 0, 0]
        self.assertEqual(c.a_vista(cond(numeros), ""), "")

    def test_estrago_4_tupla_sem_o_numero_3(self):
        """o[0] == 3: certa retorna '', estragada retorna VE"""
        numeros = [3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        self.assertEqual(c.a_vista(cond(numeros), ""), "")


if __name__ == "__main__":
    unittest.main()
