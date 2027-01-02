import struct
import unittest

import classe_dupla as D


def cre_v1(memo, nivel=8):
    """Ficha CRE V1.0 no formato v1 (c[0x33] = 0), efeitos de 48 bytes."""
    b = bytearray(0x2D4)
    b[:8], b[0x33], b[0x234] = b"CRE V1.0", 0, nivel
    struct.pack_into("<HH", b, 0x24, 40, 49)
    struct.pack_into("<II", b, 0x2B0, 0x2D4, len(memo))
    struct.pack_into("<II", b, 0x2C4, 0x2D4 + len(memo) * 12, 0)
    return bytes(b) + b"".join(m.encode().ljust(12, b"\0") for m in memo)


def ficha_v1(classe, marca, niveis, xp=1000, pericias=()):
    """Ficha v1 com efeitos de pericia (op=233), valor no offset 4 do efeito."""
    b = bytearray(cre_v1([]))
    struct.pack_into("<I", b, 0x10, 0x8800 | marca)
    struct.pack_into("<I", b, 0x18, xp)
    b[0x234:0x236], b[0x273] = bytes(niveis), classe
    eo = 0x2D4
    en = len(pericias)
    struct.pack_into("<II", b, 0x2C4, eo, en)
    for v in pericias:
        e = bytearray(48)
        struct.pack_into("<H", e, 0, 233)
        struct.pack_into("<I", e, 4, v)
        b += e
    return bytes(b)


def pericia_bits(b, eo, i=0):
    """bits 0-2 do valor da pericia do efeito i."""
    p = eo + i * 48
    onde = p + 4
    return struct.unpack_from("<I", b, onde)[0] & 7


class TestesMutantes(unittest.TestCase):
    """Testes que pegam as corrupções na função converter."""

    def test_v1_pericia_converte_bits_0_2(self):
        """v=8 (classe ativa=0, outra=1) -> max(0,1)=1, bits 0-2 devem ser 1."""
        a = ficha_v1(7, D.GUERREIRO, (8, 9), 1000, [8])
        b = D.converter(a)
        eo = struct.unpack_from("<I", b, 0x2C4)[0]
        self.assertEqual(pericia_bits(b, eo), 1)

    def test_v1_pericia_onde_offset_p_mais_4(self):
        """Onde = p + 4. Com p + 5, escreve no byte errado e p + 4 fica inalterado."""
        a = ficha_v1(7, D.GUERREIRO, (8, 9), 1000, [8])
        b = D.converter(a)
        eo = struct.unpack_from("<I", b, 0x2C4)[0]
        self.assertEqual(struct.unpack_from("<I", b, eo + 4)[0] & 7, 1)

    def test_v1_dois_efeitos_tamanho_48(self):
        """Com 2 efeitos, o segundo começa em eo + 48. Com 49, lê o segundo no offset errado."""
        a = ficha_v1(7, D.GUERREIRO, (8, 9), 1000, [8, 8])
        b = D.converter(a)
        eo = struct.unpack_from("<I", b, 0x2C4)[0]
        self.assertEqual(pericia_bits(b, eo, 0), 1)
        self.assertEqual(pericia_bits(b, eo, 1), 1)


if __name__ == "__main__":
    unittest.main()
