import struct
import unittest

import provar_subraca as p


def ficha(sub=3, pacote=b"SR_DROW"):
    e = bytearray(264)
    struct.pack_into("<I", e, 8, 187)
    struct.pack_into("<i", e, 0x14, sub)
    e[0xA8:0xAF] = b"SUBRACE"
    g = bytearray(264)
    struct.pack_into("<I", g, 8, 142)
    struct.pack_into("<H", g, 0x1C, 1)
    g[0x8C:0x8C + len(pacote)] = pacote
    b = bytearray(0x2D4)
    b[:8] = b"CRE V1.0"
    b[0x33] = 1
    struct.pack_into("<II", b, 0x2A0, 0x2D4, 1)
    struct.pack_into("<II", b, 0x2C4, 0x2D4 + 12, 2)
    return bytes(b) + b"SRFFIRE\0\0\0\0\0" + bytes(e) + bytes(g)


class SubRaca(unittest.TestCase):
    def test_julgar(self):
        self.assertEqual(p.julgar(ficha(), 3, "SR_DROW", {"SRFFIRE"}), [])
        self.assertEqual(len(p.julgar(ficha(0, b"X"), 3, "SR_DROW", {"SRFFIRE", "UVDESC"})), 3)

    def test_lua_troca_a_tela_da_raca(self):
        t = p.lua()
        self.assertIn("uvSubPronto()", t)
        self.assertNotIn(p.RACA, t)


if __name__ == "__main__":
    unittest.main()
