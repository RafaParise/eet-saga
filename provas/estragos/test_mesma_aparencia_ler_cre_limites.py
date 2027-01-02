"""test_novo.py - prova que detecta estragos na função ler_cre"""
import struct
import unittest

import mesma_aparencia as m


class TestEstragosLerCre(unittest.TestCase):
    """Testes que detectam mutações na função ler_cre"""

    def test_buffer_exato_0x2D4_passa_no_certo(self):
        """Buffer com exatamente 0x2D4 bytes deve ser processado pelo código correto"""
        # Cria um buffer com exatamente 0x2D4 bytes (756)
        # O código correto (com <) aceita len(b) >= 0x2D4
        # O estragado (com <=) exige len(b) > 0x2D4, ou seja, pelo menos 0x2D5
        b = bytearray(0x2D4)
        b[:8] = b"CRE V1.0"
        struct.pack_into("<i", b, 8, 42)
        struct.pack_into("<I", b, 0x28, 0x1000)
        b[0x2C:0x33] = bytes(range(7))
        b[0x33] = 1
        b[0x272] = 3
        b[0x273] = 4
        struct.pack_into("<II", b, 0x2C4, 0, 0)  # onde=0, quantos=0 (nada para ler)
        
        # O código correto (com <) deve processar este buffer
        resultado = m.ler_cre(bytes(b))
        self.assertIsNotNone(resultado)
        self.assertEqual(resultado[0], 42)  # ref
        self.assertEqual(resultado[1], 0x1000)  # corpo


if __name__ == "__main__":
    unittest.main()
