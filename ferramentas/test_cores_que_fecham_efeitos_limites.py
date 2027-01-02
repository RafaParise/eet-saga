import struct
import unittest

import cores_que_fecham as c


class TestEstragos(unittest.TestCase):
    def test_estrago_linha_24_eff_tamanho_36(self):
        # certeza aceita len(d) == 36 (0x24); estragado exige >= 37 e devolve []
        d = bytearray(36)
        d[:4] = b"EFF "
        struct.pack_into("<I", d, 0x10, 7)
        struct.pack_into("<II", d, 0x1C, 30, 7)
        self.assertEqual(c.ruins(c.efeitos(bytes(d), "eff"), 256), [(7, 30, 7)])

    def test_estrago_linha_30_cre_v2_terceiro_efeito(self):
        # certeza lê 2 efeitos (passo 264); estragado lê um terceiro em o+528
        d = bytearray(1600)
        d[:8] = b"CRE V1.0"
        d[0x33] = 1
        struct.pack_into("<II", d, 0x2C4, 0x2D4, 2)
        struct.pack_into("<I", d, 0x2D4 + 8, 99)
        struct.pack_into("<II", d, 0x2D4 + 0x14, 0, 0)
        struct.pack_into("<I", d, 0x2D4 + 264 + 8, 99)
        struct.pack_into("<II", d, 0x2D4 + 264 + 0x14, 0, 0)
        struct.pack_into("<I", d, 0x2D4 + 528 + 8, 7)
        struct.pack_into("<II", d, 0x2D4 + 528 + 0x14, 30, 7)
        self.assertEqual(c.ruins(c.efeitos(bytes(d), "cre"), 256), [])

    def test_estrago_linha_31_cre_v1_passo_49(self):
        # certeza passo 48; estragado passo 49 lê opcode 7 desalinhado em o+49
        d = bytearray(900)
        d[:8] = b"CRE V1.0"
        d[0x33] = 0
        struct.pack_into("<II", d, 0x2C4, 0x2D4, 2)
        struct.pack_into("<HBBII", d, 0x2D4, 99, 0, 0, 0, 0)
        struct.pack_into("<HBBII", d, 0x2D4 + 48, 1792, 0, 0, 30, 0x00000700)
        self.assertEqual(c.ruins(c.efeitos(bytes(d), "cre"), 256), [])

    def test_estrago_linha_32_itm_tamanho_exato_0x72(self):
        # certeza aceita len(d) == 0x72; estragado (<=) devolve []
        d = bytearray(0x72)
        d[:8] = b"ITM V1  "
        struct.pack_into("<I", d, 0x6A, 66)
        struct.pack_into("<HBBII", d, 66, 7, 1, 2, 30, 7)
        self.assertEqual(c.ruins(c.efeitos(bytes(d), "itm"), 256), [(7, 30, 7)])


if __name__ == "__main__":
    unittest.main()
