import unittest

import furia_animal


class TestFilhoEstragoLinha26(unittest.TestCase):
    def test_filho_sem_recurso_corta_o_nome_em_sete_caracteres(self):
        # nome com 8 caracteres: o oitavo entra so na linha estragada ([:8])
        self.assertEqual(furia_animal.filho("abcdefgh", ""), "abcdefgb")


if __name__ == "__main__":
    unittest.main()
