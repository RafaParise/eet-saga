import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import editar_personagem as E  # noqa: E402


def ficha():
    f = bytearray(0x2D4)
    f[:8], f[0x33], f[0x238:0x23F] = b"CRE V1.0", 1, bytes([10, 0, 10, 10, 10, 10, 10])
    vagas = len(f)
    f += struct.pack("<h", -1) * 38 + bytes(4)
    struct.pack_into("<I", f, 0x2B8, vagas)
    sabe = len(f)
    f += struct.pack("<8sHH", b"SPWI112", 0, 1)
    struct.pack_into("<II", f, 0x2A0, sabe, 1)
    for p in (0x2B0, 0x2BC, 0x2C4):
        struct.pack_into("<II", f, p, len(f), 0)
    return bytes(f)


def gam(nome=b"Lia"):
    g = bytearray(0x100)
    f = ficha()
    struct.pack_into("<II", g, 0x20, len(g), 1)
    r = bytearray(352)
    struct.pack_into("<II", r, 4, len(g) + 352, len(f))
    r[0xC0:0xC0 + len(nome)] = nome
    return bytes(g + r + f)


class Testes(unittest.TestCase):
    def test_aplicar_substitui_em_vez_de_inserir(self):
        g = E.aplicar(gam(), "lia", ouro=77, atributos=[("forca", 18)], xp=5000)
        self.assertEqual(len(g), len(gam()))


if __name__ == "__main__":
    unittest.main()
