import unittest
import fichas_iwd2 as F


class TestEstragosRegra(unittest.TestCase):
    def test_estrago_limite_160_exato(self):
        # 160 chars: corpo() traduz, mas a regra certa exige len < 160 e retorna None.
        s = "1" + "." * 159
        self.assertEqual(len(s), 160)
        self.assertIsNone(F.regra(s))

    def test_estrago_ou_sem_gatilho(self):
        # "Touch": sem digito/cast/restricted, menor que 160. A regra certa retorna None;
        # a estragada com "or" chama corpo() e traduz.
        self.assertIsNone(F.regra("Touch"))


if __name__ == "__main__":
    unittest.main()
