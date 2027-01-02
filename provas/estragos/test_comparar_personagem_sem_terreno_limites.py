import collections
import struct
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as C  # noqa: E402


def cre(memo, nivel=8):
    b = bytearray(0x2D4)
    b[:8], b[0x33], b[0x234] = b"CRE V1.0", 1, nivel
    struct.pack_into("<HH", b, 0x24, 40, 49)
    struct.pack_into("<II", b, 0x2B0, 0x2D4, len(memo))
    return bytes(b) + b"".join(m.encode().ljust(12, b"\0") for m in memo)


def efeito(op, modo, par1, fonte):
    """ficha com um efeito v2: (numero do efeito, modo, par1, magia de origem)"""
    b = bytearray(cre([]))
    struct.pack_into("<II", b, 0x2C4, len(b), 1)
    e = bytearray(264)
    struct.pack_into("<I", e, 8, op)
    struct.pack_into("<H", e, 0x1C, modo)
    struct.pack_into("<i", e, 0x14, par1)
    e[0x8C:0x8C + len(fonte)] = fonte.encode()
    b += e
    return C.ler_cre(bytes(b))


class Testes(unittest.TestCase):
    def test_sem_terreno_remove_par1_50(self):
        # estragos 1 e 2: par1 50 virou 51, ou k[2] virou k[3]; par1 50 e fonte do terreno saem na certeza, ficam na estragada
        f = efeito(59, 1, 50, "UVRN01B")
        self.assertEqual(C.sem_terreno(f)["efeitos"], collections.Counter())

    def test_sem_terreno_remove_par1_menos_10(self):
        # estrago 3: par1 -10 virou -11; par1 -10 e fonte do terreno saem na certeza, ficam na estragada
        f = efeito(59, 1, -10, "UVRN01B")
        self.assertEqual(C.sem_terreno(f)["efeitos"], collections.Counter())

    def test_sem_terreno_remove_par1_menos_7(self):
        # estrago 4: par1 -7 virou -8; par1 -7 e fonte do terreno saem na certeza, ficam na estragada
        f = efeito(59, 1, -7, "UVRN01B")
        self.assertEqual(C.sem_terreno(f)["efeitos"], collections.Counter())


if __name__ == "__main__":
    unittest.main()
