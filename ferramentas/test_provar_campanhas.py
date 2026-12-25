import struct
import tempfile
import unittest
from pathlib import Path

import provar_campanhas as p


class Campanhas(unittest.TestCase):
    def test_julgar(self):
        self.assertTrue(p.julgar("bg1", ["BG2600", "BG2600"]))
        self.assertFalse(p.julgar("bg1", ["AR0602"]))
        self.assertFalse(p.julgar("iwd1", []))
        self.assertTrue(p.julgar("bp1", [], "x BPINTRO,m_nValue=3"))
        self.assertFalse(p.julgar("bp2", [], "x BPINTRO,m_nValue=3"))

    def test_area_do_protagonista(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "000000056-Salvamento"
            d.mkdir()
            g = bytearray(0x40 + 352)
            struct.pack_into("<II", g, 0x20, 0x40, 1)
            g[0x58:0x60] = b"id0000\0\0"
            (d / "BALDUR.gam").write_bytes(g)
            self.assertEqual(p.areas(t), ["ID0000"])


if __name__ == "__main__":
    unittest.main()
