import struct
import unittest

import corpos_armas as c


class Teste(unittest.TestCase):
    def test_le_tipo_letras_e_icone(self):
        b = bytearray(0x72)
        struct.pack_into("<H", b, 0x1C, 20)
        b[0x22:0x24], b[0x3A:0x42] = b"S1", b"ISW1H01\0"
        self.assertEqual(c.do_item(bytes(b)), (20, "S1", "ISW1H01"))


if __name__ == "__main__":
    unittest.main()
