import unittest

import presos_ao_alinhamento as p


class L:
    def ler(self, n, e):
        return b"2DA V1.0\n0\n      L_G L_N L_E N_G N_N N_E C_G C_N C_E\nCLASSEA 1 0 0 0 0 0 0 0 0\nCLASSEB 1 1 1 1 1 1 1 1 1\n"


class PrimeiraClasseDeDadosNaoEhPulada(unittest.TestCase):
    def test_primeira_classe_que_recusa_lado_aparece_no_resultado(self):
        self.assertEqual(p.classes(L()), {"CLASSEA": {"bom"}})


if __name__ == "__main__":
    unittest.main()
