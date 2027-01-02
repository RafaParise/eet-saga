"""test_novo.py - prova que a linha certa de ruins aceita gradiente 0 e a estragada nao"""
import struct
import unittest

import cores_que_fecham as c


def efeito(op, a, b):
    d = bytearray(272)
    d[:8] = b"EFF V2.0"
    struct.pack_into("<I", d, 0x10, op)
    struct.pack_into("<II", d, 0x1C, a, b)
    return bytes(d)


class TestCoresQueFecham(unittest.TestCase):
    def test_gradiente_zero_com_lugar_valido_nao_e_ruim(self):
        d = efeito(7, 0, 0x00)
        self.assertEqual(c.ruins(c.efeitos(d, "eff"), 256), [])


if __name__ == "__main__":
    unittest.main()
