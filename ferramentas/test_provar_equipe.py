import struct
import unittest

import provar_equipe as p


def ficha(cor=1, estrelas=2, sabe=(), ap=()):
    b = bytearray(0x2D4 + 264)
    for r in ap:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, 292)
        struct.pack_into("<H", e, 0x1C, 9)
        e[0x8C:0x8C + len(r)] = r
        b += e
    struct.pack_into("<II", b, 0x2A0, len(b), len(sabe))
    for r in sabe:
        b += r.ljust(12, b"\0")
    b[:8] = b"CRE V1.0"
    b[0x33] = 1
    b[0x2C] = cor
    struct.pack_into("<II", b, 0x2C4, 0x2D4, 1 + len(ap))
    struct.pack_into("<I", b, 0x244, 0x40100000)
    b[0x234] = 1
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

    def test_tabela_do_kit(self):
        clab = "2DA V1.0\n****\n 1 2\nA GA_UVTD02 GA_UVTD02\nB **** GA_UVTD01\nC AP_UVHE01A AP_UVHE01A\n"
        kits = "2DA V1.0\n*\n ROWNAME\n1 X 1 1 1 CLABFI02 1\n16 Y 1 1 1 CLABDR02 1\n"
        l = type("L", (), {"ler": lambda _, n, t: {"kitlist": kits, "clabdr02": clab}[n].encode()})()
        t = p.da_tabela(l, ficha())
        self.assertEqual(t, {"GA": {"UVTD02": 1}, "AP": {"UVHE01A": 1}})
        certo = ficha(sabe=[b"UVTD02"], ap=[b"UVHE01A"])
        self.assertEqual(p.comparar(ficha(), certo, tabela=t), [])
        self.assertTrue(p.comparar(ficha(), certo))
        self.assertIn("sabe", p.comparar(ficha(), ficha(sabe=[b"UVTD02"] * 2), tabela=t)[0])  # em dobro
        self.assertIn("efeitos", p.comparar(ficha(), ficha(sabe=[b"UVTD02"], ap=[b"UVHE01A"] * 2), tabela=t)[0])
        self.assertIn("nao chegou", p.comparar(ficha(), ficha(), tabela=t)[0])
        self.assertIn("UVTD01", p.comparar(ficha(), ficha(sabe=[b"UVTD02", b"UVTD01"]), tabela=t)[0])  # de nivel que ainda nao veio

    def test_lugar_na_lista(self):
        self.assertEqual(len(p.LUGAR), 6)
        self.assertIn("equipe:6", p.passos("OGBERSER"))


if __name__ == "__main__":
    unittest.main()
