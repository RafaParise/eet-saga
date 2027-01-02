"""Testes que reprova estragos na função pedidos."""
import unittest
import struct
import cobertura_bonecos as c


class TestEstragos(unittest.TestCase):
    def test_estrago_1_arquivo_nao_itm_com_tamanho_suficiente(self):
        """Estrago 1: 'and' em vez de 'or' deixa passar arquivo que não é ITM."""
        b = bytearray(0x72)
        b[:4] = b"XXXX"  # não é ITM
        b[0x18] = 4  # larga
        struct.pack_into("<H", b, 0x1C, 20)  # espada (tipo válido)
        b[0x3A:0x3E] = b"ICON"
        self.assertIsNone(c.pedidos(bytes(b)))

    def test_estrago_2_slice_letras_estragado(self):
        """Estrago 2: slice 0x22:37 em vez de 0x22:0x24 lê bytes extras."""
        b = bytearray(0x72)
        b[:8] = b"ITM V1  "
        b[0x18] = 4  # larga
        struct.pack_into("<H", b, 0x1C, 20)  # espada
        b[0x22:0x24] = b"S1"  # letras corretas
        b[0x24] = ord("X")  # byte extra que o slice estragado inclui
        b[0x3A:0x3E] = b"ICON"
        result = c.pedidos(b)
        self.assertIsNotNone(result)
        self.assertEqual(result[1], "S1")

    def test_estrago_3_arco_golpe_tipo_2(self):
        """Estrago 3: 16 em vez de 15 na verificação de arco tipo 2."""
        b = bytearray(0x72 + 56)
        b[:8] = b"ITM V1  "
        b[0x18] = 4  # larga
        struct.pack_into("<H", b, 0x1C, 15)  # arco
        b[0x22:0x24] = b"A1"
        b[0x3A:0x3E] = b"ICON"
        struct.pack_into("<IH", b, 0x64, 0x72, 1)
        b[0x72] = 2  # golpe tipo 2
        struct.pack_into("<3H", b, 0x72 + 0x2C, 100, 100, 100)
        result = c.pedidos(b)
        self.assertIsNotNone(result)
        self.assertNotIn("O", result[2])

    def test_estrago_4_duas_maos_golpe_tipo_2(self):
        """Estrago 4: 'duas - "O"' causa TypeError em vez de concatenar."""
        b = bytearray(0x72 + 56)
        b[:8] = b"ITM V1  "
        b[0x18] = 6  # larga + duas
        struct.pack_into("<H", b, 0x1C, 20)  # espada
        b[0x22:0x24] = b"S1"
        b[0x3A:0x3E] = b"ICON"
        struct.pack_into("<IH", b, 0x64, 0x72, 1)
        b[0x72] = 2  # golpe tipo 2
        struct.pack_into("<3H", b, 0x72 + 0x2C, 100, 100, 100)
        result = c.pedidos(b)
        self.assertIsNotNone(result)
        self.assertIn("DO", result[2])


if __name__ == "__main__":
    unittest.main()
