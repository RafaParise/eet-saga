import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from defeitos import resistencias_absurdas  # noqa: E402


def spl(*efeitos):
    d = bytearray(b"SPL V1  " + bytes(0x6A))
    struct.pack_into("<I", d, 0x6A, len(d))
    return bytes(d) + b"".join(struct.pack("<H2xiI36x", *e) for e in efeitos)


class Resistencias(unittest.TestCase):
    def test_texto_no_lugar_do_numero(self):
        self.assertEqual(resistencias_absurdas(spl((27, 284411, 0), (28, 10, 185), (30, 10, 0))), {"ácido 284411 tipo 0", "frio 10 tipo 185"})

    def test_o_normal_passa(self):
        self.assertEqual(resistencias_absurdas(spl((27, 100, 1), (28, -50, 0), (139, 284411, 0))), set())


if __name__ == "__main__":
    unittest.main()
