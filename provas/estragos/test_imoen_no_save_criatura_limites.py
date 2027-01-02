"""test_novo.py - prova que pega o estrago na funcao criatura (01/01/2027)"""
import struct
import unittest

import imoen_no_save as m


class TestCriaturaEstrago(unittest.TestCase):
    """Provas que a funcao criatura le 'conversa' no offset correto (0x2CC)."""

    def test_criatura_conversa_offset_0x2CC_diferente_de_717(self):
        """Se o offset 0x2CC (716) e 717 tiverem strings diferentes, a funcao deve ler de 0x2CC."""
        c = bytearray(0x2D4)
        c[0x33] = 1
        c[0x280:0x280 + 6] = b"IMOEN2"
        c[0x248:0x24F] = b"BDIMOEN"
        struct.pack_into("<II", c, 0x2C4, 0x2D4, 1)
        c[716:724] = b"CERTO\0\0\0"
        c += bytes(264)

        criatura_bytes = bytes(c)
        resultado = m.criatura(criatura_bytes)

        self.assertEqual(resultado["conversa"], "CERTO")
        self.assertEqual(resultado["nome"], "imoen2")
        self.assertEqual(resultado["roteiro"], "BDIMOEN")
        self.assertEqual(resultado["proprias"], {})


if __name__ == "__main__":
    unittest.main()
