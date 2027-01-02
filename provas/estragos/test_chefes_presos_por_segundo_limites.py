"""Testes para pegar mutacoes na função por_segundo"""
import unittest
import chefes_presos as c


class TestPorSegundo(unittest.TestCase):
    """Testes da função por_segundo: vida por segundo do efeito 98.
    
    IESDP: p2=2 -> p1 por segundo; p2=3 -> 1 a cada p1 segundos; p2=4 -> p1 por rodada (6s);
    p2=0,1 -> p1 por cento (raros); outros -> 0.
    """

    def test_p2_fora_do_dicionario_retorna_zero(self):
        """p2=5 (não está em {2,3,4}) deve retornar 0.
        
        Mutacao 1 muda o default de 0 para 1: com p2=5, original=0, mutado=1.
        """
        self.assertEqual(c.por_segundo(10, 5), 0)
        self.assertEqual(c.por_segundo(0, 99), 0)
        self.assertEqual(c.por_segundo(-5, 1), 0)

    def test_p2_tipo_3_com_p1_igual_a_1_retorna_1(self):
        """p2=3 (1 a cada p1 segundos) com p1=1 deve retornar 1.0.
        
        Mutacao 3 muda a condição de p1>0 para p1>1: com p1=1, original=1.0, mutado=0.
        """
        self.assertEqual(c.por_segundo(1, 3), 1.0)

    def test_p2_tipo_3_com_p1_igual_a_0_retorna_zero(self):
        """p2=3 com p1=0 deve retornar 0 (evita divisão por zero).
        
        Mutacao 2 muda p1>0 para p1>=0: com p1=0, original=0, mutado levanta ZeroDivisionError.
        """
        self.assertEqual(c.por_segundo(0, 3), 0)

    def test_p2_tipo_2_retorna_p1(self):
        """p2=2 (p1 por segundo) retorna p1 direto."""
        self.assertEqual(c.por_segundo(6, 2), 6)
        self.assertEqual(c.por_segundo(0, 2), 0)
        self.assertEqual(c.por_segundo(-3, 2), -3)

    def test_p2_tipo_4_retorna_p1_dividido_por_6(self):
        """p2=4 (p1 por rodada de 6s) retorna p1/6."""
        self.assertEqual(c.por_segundo(6, 4), 1.0)
        self.assertEqual(c.por_segundo(12, 4), 2.0)
        self.assertEqual(c.por_segundo(0, 4), 0.0)

    def test_p2_tipo_3_com_p1_maior_que_1(self):
        """p2=3 com p1>1 retorna 1/p1."""
        self.assertEqual(c.por_segundo(2, 3), 0.5)
        self.assertEqual(c.por_segundo(4, 3), 0.25)

    def test_p2_com_bits_altos_usa_apenas_16_bits(self):
        """p2 usa apenas os 16 bits baixos (p2 & 0xFFFF)."""
        self.assertEqual(c.por_segundo(6, 2), c.por_segundo(6, 2 + 0x10000))
        self.assertEqual(c.por_segundo(6, 3), c.por_segundo(6, 3 + 0x10000))
        self.assertEqual(c.por_segundo(6, 4), c.por_segundo(6, 4 + 0x10000))


if __name__ == "__main__":
    unittest.main()
