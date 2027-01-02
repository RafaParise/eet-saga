import struct
import unittest

import so_acrescenta as s


def spl(efeitos, nome=1):
    cab = bytearray(0x72)
    struct.pack_into("<I", cab, 8, nome)
    struct.pack_into("<IHI", cab, 0x64, 0x72, 1, 0x72 + 40)
    struct.pack_into("<H", cab, 0x70, len(efeitos))
    hab = bytearray(40)
    struct.pack_into("<HH", hab, 0x1E, len(efeitos), 0)
    return bytes(cab) + bytes(hab) + b"".join(bytes([e]) * 48 for e in efeitos)


class TestesMutantes(unittest.TestCase):

    def test_estrag0_linha38_spl_habilidade_slice_vazio(self):
        # Linha 38: oh + i*passo virou oh + i + passo. Com i=0 o slice fica vazio.
        base = spl([1])
        hab = bytearray(base[0x72:0x72 + 40])
        hab[5] = 9
        depois = base[:0x72] + bytes(hab) + base[0x72 + 40:]
        parte_certeiro = s.partes("x.spl", base)
        parte_estragado = s.partes("x.spl", depois)
        self.assertIsNotNone(parte_certeiro)
        self.assertIsNotNone(parte_estragado)
        self.assertNotEqual(parte_certeiro, parte_estragado)

    def test_estrag1_linha55_bam_paleta_offset(self):
        # Linha 55: ol + 2*p virou ol - 2*p. Com p=1 leem posições diferentes da paleta.
        nf, nc = 2, 1
        of = 24
        op = of + 12 * nf + 4
        ol = op + 1024
        od = ol + 2 * nf

        q, d = b"", b""
        for x in (b"ab", b"cd"):
            q += struct.pack("<HHhhI", len(x), 1, 0, 0, (od + len(d)) | 1 << 31)
            d += x

        pal1 = bytearray(1024)
        pal1[2] = 0
        pal2 = bytearray(1024)
        pal2[2] = 1

        def monta(pal):
            b = bytearray()
            b += b"BAM V1  "
            b += struct.pack("<HBB3I", nf, 1, 0, of, op, ol)
            b += q
            b += struct.pack("<HH", nf, nc)
            b += bytes(pal)
            b += struct.pack(f"<{nc}H", 1)
            b += d
            return bytes(b)

        parte_certeiro = s.partes("x.bam", monta(pal1))
        parte_estragado = s.partes("x.bam", monta(pal2))
        self.assertIsNotNone(parte_certeiro)
        self.assertIsNotNone(parte_estragado)
        self.assertNotEqual(parte_certeiro, parte_estragado)

    def test_estrag3_linha64_key_entrada_um_byte_a_mais(self):
        # Linha 64: slice de 14 virou 15 bytes. Com 2 entries, o segundo começa
        # com um byte que pertence ao primeiro no estragado.
        b = bytearray(150)
        struct.pack_into("<IIII", b, 8, 0, 2, 16, 30)  # nb=0, nr=2, ob=16, onr=30
        b[30:44] = b"A" * 14
        b[44:58] = b"B" * 14
        b[44] = ord("X")  # byte extra que o estragado lê no início do entry 2

        parte_certeiro = s.partes("x.key", bytes(b))
        self.assertIsNotNone(parte_certeiro)
        self.assertEqual(parte_certeiro, [b"A" * 14, b"X" + b"B" * 13])


if __name__ == "__main__":
    unittest.main()
