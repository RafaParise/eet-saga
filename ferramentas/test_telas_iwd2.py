import struct
import unittest
import zlib

import telas_iwd2 as t

VERDE, VERM, AZUL = bytes((0, 255, 0, 0)), bytes((0, 0, 255, 0)), bytes((255, 0, 0, 0))
PAL = VERDE + VERM + AZUL + bytes(253 * 4)


def bam():
    # 1 quadro 3x1 comprimido: vermelho e dois transparentes; 1 ciclo
    cab = b"BAM V1  " + struct.pack("<HBB3I", 1, 1, 0, 24, 40, 40 + 1024)
    return cab + struct.pack("<HHhhI", 3, 1, 0, 0, 1066) + struct.pack("<HH", 1, 0) + PAL + struct.pack("<H", 0) + bytes([1, 0, 1])


class Teste(unittest.TestCase):
    def test_bam_rle_e_bamc(self):
        for d in (bam(), b"BAMCV1  " + struct.pack("<I", len(bam())) + zlib.compress(bam())):
            im = t.Bam(d).quadro(0)
            self.assertEqual([im.getpixel((x, 0)) for x in range(3)], [(255, 0, 0, 255), (0, 255, 0, 0), (0, 255, 0, 0)])

    def test_mos_de_dois_blocos(self):
        d = b"MOS V1  " + struct.pack("<4H2I", 65, 1, 2, 1, 64, 24) + PAL * 2 + struct.pack("<2I", 0, 64) + b"\1" * 64 + b"\2"
        im = t.mos(d)
        self.assertEqual((im.size, im.getpixel((63, 0)), im.getpixel((64, 0))), ((65, 1), (255, 0, 0, 255), (0, 0, 255, 255)))

    def test_bifc(self):
        a, b = b"x" * 50, b"y" * 7
        d = b"BIFCV1.0" + struct.pack("<I", 57)
        for p in (a, b):
            z = zlib.compress(p)
            d += struct.pack("<II", len(p), len(z)) + z
        self.assertEqual(t.abrir_bif(d), a + b)

    def test_chu_botao(self):
        jan = struct.pack("<8H8s2H", 3, 0, 1, 2, 30, 40, 1, 1, b"FUNDO", 0, 0)
        bot = struct.pack("<I4HB", 9, 5, 6, 7, 8, 0) + b"\0" + struct.pack("<8s10B", b"BOTAO", 2, 0, 0, 0, 1, 0, 2, 0, 3, 0)
        d = b"CHUIV1  " + struct.pack("<3I", 1, 48, 20) + jan + struct.pack("<II", 56, len(bot)) + bot
        j, = t.chu(d)
        self.assertEqual((j["id"], j["mos"], j["w"]), (3, "FUNDO", 30))
        c, = j["controles"]
        self.assertEqual((c["tipo"], c["bam"], c["ciclo"], c["preso"], c["desligado"]), ("botao", "BOTAO", 2, 1, 3))

    def test_recusa_saida_no_projeto(self):
        with self.assertRaises(SystemExit):
            t.fora_do_projeto(t.RAIZ / "docs")


if __name__ == "__main__":
    unittest.main()
