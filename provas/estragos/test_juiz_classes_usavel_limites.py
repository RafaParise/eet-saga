import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import juiz_classes as j


class Juiz(unittest.TestCase):







    def test_usavel_shift_0x2B_estraga_com_17(self):
        """Prova que item[0x2B] << 16 está correto (não << 17).
        Com mascara 0x10000 (bit 16): certo retorna False (bit 16 setado), estragado retorna True."""
        d = bytearray(0x72)
        d[0x29] = 0
        d[0x2B] = 1
        d[0x2D] = 0
        d[0x2F] = 0
        mascara = 0x10000
        # Certo: resultado tem bit 16 setado -> not True = False
        # Estragado: resultado nao tem bit 16 -> not False = True
        self.assertFalse(j.usavel(d, 30, mascara))  # certo deve ser False

    def test_usavel_indice_0x2D_estraga_com_46(self):
        """Prova que item[0x2D] está correto (não item[46]).
        O byte 0x2D (45) vs item[46] (46): byte diferente."""
        d = bytearray(0x72)
        d[0x29] = 0
        d[0x2B] = 0
        # item[0x2D] = 1 (byte 45)
        # item[46] seria byte 46, que é diferente
        d[0x2D] = 1
        d[0x2F] = 0
        mascara = 0x100
        # Com item[0x2D]=1, o bit 8 do resultado é 1
        # 1 << 8 = 256 = 0x100
        # resultado & 0x100 = 0x100 (não zero)
        # not 0x100 = False
        self.assertFalse(j.usavel(d, 30, mascara))

    def test_usavel_indice_0x2F_estraga_com_48(self):
        """Prova que item[0x2F] está correto (não item[48]).
        O byte 0x2F (47) vs item[48] (48): byte diferente."""
        d = bytearray(0x72)
        d[0x29] = 0
        d[0x2B] = 0
        d[0x2D] = 0
        # item[0x2F] = 1 (byte 47)
        # item[48] seria byte 48, que é diferente
        d[0x2F] = 1
        mascara = 0x01
        # Com item[0x2F]=1, o bit 0 do resultado é 1
        # 1 & 0x01 = 1
        # not 1 = False
        self.assertFalse(j.usavel(d, 30, mascara))  # certo deve ser False

if __name__ == "__main__":
    unittest.main()
