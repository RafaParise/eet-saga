import unittest
import medir_classes as m


class TestReferencia(unittest.TestCase):
    def test_cada_degrau_vale_do_proprio_nivel_ate_o_anterior_ao_seguinte(self):
        """Os numeros sao regua e podem mudar; a fronteira entre os degraus nao."""
        for agora, depois in zip(m.ALVO, m.ALVO[1:]):
            self.assertEqual(m.referencia(agora[0]), agora[1:])
            self.assertEqual(m.referencia(depois[0] - 1), agora[1:])


if __name__ == "__main__":
    unittest.main()
