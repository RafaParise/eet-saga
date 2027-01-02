"""prova do estrago da linha 96 (>= virou >)"""
import unittest

import despedidas_do_tob as d

FICA = ("", "JoinParty()", None, 1)
ABRE = 'Global("KickedOut","LOCALS",0)'


class TestIndiceForaDoRange(unittest.TestCase):
    def test_indice_igual_ao_tamanho_do_dialogo_sempre_sai(self):
        # i == len(estados): a linha certa retorna True (sai); a estragada (>) cai em IndexError
        estados = {"x": [(ABRE, 1, [FICA])]}
        self.assertTrue(d.sai(estados.get, "x", 1, 21, "AR5500")[0] is True)


if __name__ == "__main__":
    unittest.main()
