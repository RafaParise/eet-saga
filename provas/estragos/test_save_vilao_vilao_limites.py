import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import save_vilao as s


def gam():
    g = bytearray(0x100 + 2 * 0x160 + 2 * 0x300)
    g[:8] = b"GAMEV2.0"
    struct.pack_into("<II", g, 0x20, 0x100, 2)
    struct.pack_into("<I", g, 0x54, 120)
    for i, ordem in enumerate((1, 0)):
        c = 0x100 + 2 * 0x160 + 0x300 * i
        struct.pack_into("<HI", g, 0x100 + 0x160 * i + 2, ordem, c)
        g[c:c + 4], g[c + 0x44], g[c + 0x27B] = b"CRE ", 120, 0x11
    return bytes(g)


class TestVilao(unittest.TestCase):
    def test_reputacao_padrao_e_1(self):
        """vilao(g) sem reputacao usa 1, nao 2 (linha 36)."""
        g = gam()
        r = s.vilao(g)
        rep, al = s.ler(r)
        self.assertEqual(rep, 1)
        self.assertEqual(al, 0x33)

    def test_reputacao_multiplica_por_10(self):
        """reputacao * 10 no offset 0x44, nao + 10 (linha 44, estrago 2)."""
        g = gam()
        r = s.vilao(g, reputacao=1)
        onde = next(c for ordem, c in s.fichas(r) if ordem == 0)
        self.assertEqual(r[onde + 0x44], 10)
        self.assertEqual(r[onde + 0x27B], 0x33)

    def test_offset_0x44_nao_0x69(self):
        """escreve no offset 0x44 da ficha, nao no 0x69 (linha 44, estrago 4)."""
        g = gam()
        r = s.vilao(g, reputacao=1)
        onde = next(c for ordem, c in s.fichas(r) if ordem == 0)
        self.assertEqual(r[onde + 0x44], 10)
        self.assertEqual(r[onde + 0x69], g[onde + 0x69])

    def test_reputacao_2_multiplica_por_10(self):
        """reputacao 2 vira 20 no offset 0x44, nao 22 (linha 44, estrago 3)."""
        g = gam()
        r = s.vilao(g, reputacao=2)
        onde = next(c for ordem, c in s.fichas(r) if ordem == 0)
        self.assertEqual(r[onde + 0x44], 20)
        self.assertEqual(r[onde + 0x27B], 0x33)


if __name__ == "__main__":
    unittest.main()
