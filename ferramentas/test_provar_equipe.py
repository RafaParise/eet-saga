import struct
import unittest

import provar_equipe as p


def ficha(cor=1, estrelas=2):
    b = bytearray(0x2D4 + 264)
    b[:8] = b"CRE V1.0"
    b[0x33] = 1
    b[0x2C] = cor
    struct.pack_into("<II", b, 0x2C4, 0x2D4, 1)
    struct.pack_into("<Iii", b, 0x2D4 + 8, 233, 0, 0)
    struct.pack_into("<ii", b, 0x2D4 + 0x14, estrelas, 97)
    return bytes(b)


class Equipe(unittest.TestCase):
    def test_pericias(self):
        self.assertEqual(p.pericias(ficha()), {97: 2})

    def test_comparar(self):
        self.assertEqual(p.comparar(ficha(), ficha(), b"eu", b"eu"), [])
        self.assertEqual(len(p.comparar(ficha(), ficha(cor=9))), 1)
        self.assertIn("pericias", p.comparar(ficha(), ficha(estrelas=1))[0])
        self.assertIn("biografia", p.comparar(ficha(), ficha(), b"eu", b"padrao")[0])

    def test_lugar_na_lista(self):
        self.assertEqual(len(p.LUGAR), 6)
        self.assertIn("equipe:6", p.passos("OGBERSER"))


if __name__ == "__main__":
    unittest.main()
