import collections
import struct
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_kits_livro as k  # noqa: E402

TABELA = {"GA_UVG71": [1], "GA_UVG73": [5], "AP_OHBANE1": [1]}


def ver(nivel, sabe=(), efeitos=None):
    x = {"sabe": collections.Counter(sabe), "memo": collections.Counter(), "efeitos": collections.Counter(efeitos or {}), "passageiros": collections.Counter()}
    with mock.patch.object(k.c, "ler_cre", lambda _: x):
        return k.erros(b"", nivel, TABELA, ["GA_OHBANE2", "AP_OHPHLM1"], {"AP_OHBANE1": 3})


MEDO = {(101, 0, "OHBANE1"): 2, (161, 0, "OHBANE1"): 1}


class Kits(unittest.TestCase):
    def test_certo(self):
        self.assertEqual(ver(1, ["UVG71"], MEDO), [])
        self.assertEqual(ver(5, ["UVG71", "UVG73"], MEDO), [])

    def test_falta_e_cedo(self):
        self.assertIn("falta", ver(5, ["UVG71"], MEDO)[0])
        self.assertIn("antes da hora", ver(1, ["UVG71", "UVG73"], MEDO)[0])

    def test_dobrado(self):
        self.assertIn("6 efeitos, esperava 3", ver(1, ["UVG71"], {(101, 0, "OHBANE1"): 6})[0])

    def test_tirado(self):
        self.assertIn("1370 tirou", ver(1, ["UVG71", "OHBANE2"], MEDO)[0])
        self.assertIn("1370 tirou", ver(1, ["UVG71"], {**MEDO, (0, 1, "OHPHLM1"): 1})[0])

    def test_duram(self):
        spl = bytearray(0x72 + 40 + 48 * 3)
        struct.pack_into("<IHI", spl, 0x64, 0x72, 1, 0x72 + 40)
        struct.pack_into("<HH", spl, 0x72 + 0x1E, 3, 0)
        for i, (op, modo) in enumerate(((101, 9), (161, 1), (267, 0))):
            struct.pack_into("<H", spl, 0x72 + 40 + 48 * i, op)
            spl[0x72 + 40 + 48 * i + 12] = modo
        self.assertEqual(k.duram(bytes(spl)), 1)


if __name__ == "__main__":
    unittest.main()
