import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bastarda2m as m  # noqa: E402


def item(carga=0, flags=0x6C, tipo=1):
    b = bytearray(0x72 + 0x38 + 0x30)
    b[:8] = b"ITM V1  "
    struct.pack_into("<I", b, 0x18, flags)
    struct.pack_into("<H", b, 0x1C, 20)
    b[0x31] = 89
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x72 + 0x38, 0, 1)
    h = 0x72
    b[h], b[h + 0x12], b[h + 0x16], b[h + 0x18] = tipo, 6, 4, 2
    struct.pack_into("<H", b, h + 0x22, carga)
    struct.pack_into("<H", b, 0x72 + 0x38, 7)
    return bytes(b)


class TestServe(unittest.TestCase):
    def test_serve_retorna_none_quando_primeiro_golpe_nao_eh_tipo_um(self):
        # linha 43: 'not hs or b[hs[0]] != 1' vs 'not hs and b[hs[0]] != 1'
        # item valido com um golpe de tipo 2: certa retorna None, estragada retorna ''
        self.assertIsNone(m.serve(item(tipo=2)))


if __name__ == "__main__":
    unittest.main()
