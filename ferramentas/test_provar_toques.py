#!/usr/bin/env python3
"""testes do provar_toques.py, sem jogo"""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_toques as pt

CERTOS = [(e, c, b if c != pt.SEM else 0) for e, (_, b) in pt.ETAPAS.items() for c in ("druida", pt.SEM, "maga") for _ in range(3)]


class Julgar(unittest.TestCase):
    def test_golpes(self):
        self.assertEqual(pt.julgar_golpes(CERTOS)[1:], ([], []))
        self.assertEqual(len(pt.julgar_golpes([(e, c, 1) for e, c, _ in CERTOS])[1]), 5)
        self.assertEqual(len(pt.julgar_golpes([])[2]), 6)

    def test_guerreiro_tambem_e_julgado(self):
        self.assertEqual(len(pt.julgar_golpes(CERTOS + [("homem", "guerreiro 2", 2)])[1]), 1)

    def test_presos(self):
        preso = {pt.LIVRE: {157, 154}, "UVT2": {154}}
        self.assertEqual(pt.julgar_presos({pt.LIVRE: set(), "UVT2": {154}}, preso)[1:], ([], []))
        self.assertEqual(len(pt.julgar_presos(preso, preso)[1]), 1)
        self.assertEqual(len(pt.julgar_presos({pt.LIVRE: set()}, {pt.LIVRE: set()})[2]), 3)
        self.assertEqual(len(pt.julgar_presos({}, {})[2]), 1)

    def test_especial(self):
        b = bytearray(0xCA)
        struct.pack_into("<I", b, 0x6A, 0x9A)
        self.assertEqual(struct.unpack_from("<i", pt.com_especial(b, -1), 0x9A + 0x2C)[0], -1)


if __name__ == "__main__":
    unittest.main()
