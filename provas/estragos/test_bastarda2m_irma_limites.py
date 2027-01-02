import struct
import unittest

import bastarda2m as m  # noqa: E402


def item(carga=0, flags=0x6C):
    b = bytearray(0x72 + 0x38 + 0x30)
    b[:8] = b"ITM V1  "
    struct.pack_into("<I", b, 0x18, flags)
    struct.pack_into("<H", b, 0x1C, 20)
    b[0x31] = 89
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x72 + 0x38, 0, 1)
    h = 0x72
    b[h], b[h + 0x12], b[h + 0x16], b[h + 0x18] = 1, 6, 4, 2
    struct.pack_into("<H", b, h + 0x22, carga)
    struct.pack_into("<H", b, 0x72 + 0x38, 7)
    return bytes(b)


class TestIrmaDuasMaos(unittest.TestCase):
    def test_irma_marca_duas_maos_no_offset_certo(self):
        # estrago da linha 80: le os flags em 25 (0x19) em vez de 0x18 (24);
        # com flags 0x6C a leitura errada pega o byte do tipo (0x14 em 0x1C)
        # e escreve lixo em 0x18; o certo eh 0x6C | 2 = 0x6E
        r = m.irma(item())
        self.assertEqual(struct.unpack_from("<I", r, 0x18)[0], 0x6E)


if __name__ == "__main__":
    unittest.main()
