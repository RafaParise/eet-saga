import struct
import unittest

import unicos_repetidos as u


def make_are(atores):
    """Cria um arquivo ARE mínimo com a lista de atores (nomes de 8 bytes, null-terminados)."""
    n = len(atores)
    d = bytearray(0x60 + n * 0x110)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<I", d, 0x54, 0x60)   # offset da tabela de atores
    struct.pack_into("<H", d, 0x58, n)      # contagem de atores
    for i, nome in enumerate(atores):
        base = 0x60 + i * 0x110
        d[base + 0x80:base + 0x88] = nome.ljust(8, b"\x00")[:8]
    return bytes(d)


class TesteAtoresAre(unittest.TestCase):
    def test_atores_are_contagem_no_offset_correto(self):
        """Estrego 1: ler contagem no offset 89 em vez de 0x58 dá valor errado."""
        d = make_are([b"ATOR01\x00"])  # n=1: byte 88=0x01, byte 89=0x00
        d = bytearray(d)
        d[90] = 0  # garante que ler short em 89 dê 0x0000
        self.assertEqual(u.atores_are(bytes(d)), {"ator01"})

    def test_atores_are_nome_no_offset_correto(self):
        """Estrego 2: ler nome no offset 129 em vez de 0x80 (128) lê lixo."""
        d = make_are([b"ATOR01\x00", b"ATOR02\x00"])
        self.assertEqual(u.atores_are(d), {"ator01", "ator02"})

if __name__ == "__main__":
    unittest.main()
