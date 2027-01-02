import unittest
import struct

import auditar_itens_texto as t


class TestAuditarItensTexto(unittest.TestCase):
    def test_estrago_linha_29_arma_check(self):
        """Testa que o estrago na linha 29 (in ARMA -> not in ARMA)
        impede que campos de arma sejam extraídos quando o tipo está em ARMA."""
        # Cria um item com tipo = 20, que está em ARMA (definido em auditar_itens_texto.py)
        b = bytearray(170)  # 0x72 + 0x38
        struct.pack_into("<H", b, 0x1C, 20)  # tipo = 20 (em ARMA)
        struct.pack_into("<IH", b, 0x64, 0x72, 1)  # oh=0x72, nh=1
        # Preenche campos que só são lidos quando nh e tipo em ARMA
        h = 0x72
        b[h + 0x12] = 10   # Velocidade
        struct.pack_into("<h", b, h + 0x14, 2)  # Acerto
        b[h + 0x18] = 1     # Dado count
        b[h + 0x16] = 6     # Dado faces
        struct.pack_into("<h", b, h + 0x1A, 3)  # Dano bonus
        
        d = t.dado(bytes(b))
        # Com o código correto, deve ter Velocidade, Acerto e Dano
        self.assertIn("Velocidade", d)
        self.assertIn("Acerto", d)
        self.assertIn("Dano", d)
        self.assertEqual(d["Velocidade"], 10)
        self.assertEqual(d["Acerto"], 2)
        self.assertEqual(d["Dano"], (1, 6, 3))

    def test_estrago_linha_31_velocidade_offset(self):
        """Testa que o estrago na linha 31 (h + 0x12 -> h - 0x12)
        lê o valor errado para Velocidade."""
        b = bytearray(170)
        struct.pack_into("<H", b, 0x1C, 20)  # tipo = 20 (em ARMA)
        struct.pack_into("<IH", b, 0x64, 0x72, 1)  # oh=0x72, nh=1
        h = 0x72
        # Valor correto em h + 0x12, valor diferente em h - 0x12
        b[h + 0x12] = 10   # Valor correto
        b[h - 0x12] = 99   # Valor que o estrago lerá
        struct.pack_into("<h", b, h + 0x14, 2)
        b[h + 0x18] = 1
        b[h + 0x16] = 6
        struct.pack_into("<h", b, h + 0x1A, 3)
        
        d = t.dado(bytes(b))
        # O código correto lê b[h + 0x12] = 10
        # O estrago leria b[h - 0x12] = 99
        self.assertEqual(d["Velocidade"], 10)

    def test_estrago_linha_32_acerto_offset(self):
        """Testa que o estrago na linha 32 (h + 0x14 -> h - 0x14)
        lê o valor errado para Acerto."""
        b = bytearray(170)
        struct.pack_into("<H", b, 0x1C, 20)
        struct.pack_into("<IH", b, 0x64, 0x72, 1)
        h = 0x72
        b[h + 0x12] = 5
        # Valor correto em h + 0x14, valor diferente em h - 0x14
        struct.pack_into("<h", b, h + 0x14, 7)   # Valor correto
        struct.pack_into("<h", b, h - 0x14, 89)  # Valor que o estrago lerá
        b[h + 0x18] = 1
        b[h + 0x16] = 6
        struct.pack_into("<h", b, h + 0x1A, 3)
        
        d = t.dado(bytes(b))
        self.assertEqual(d["Acerto"], 7)

    def test_estrago_linha_33_dano_offset(self):
        """Testa que o estrago na linha 33 (h + 0x1A -> h - 0x1A)
        lê o valor errado para o terceiro elemento de Dano."""
        b = bytearray(170)
        struct.pack_into("<H", b, 0x1C, 20)
        struct.pack_into("<IH", b, 0x64, 0x72, 1)
        h = 0x72
        b[h + 0x12] = 5
        struct.pack_into("<h", b, h + 0x14, 2)
        b[h + 0x18] = 1
        b[h + 0x16] = 6
        # Valor correto em h + 0x1A, valor diferente em h - 0x1A
        struct.pack_into("<h", b, h + 0x1A, 11)   # Valor correto
        struct.pack_into("<h", b, h - 0x1A, 22)   # Valor que o estrago lerá
        
        d = t.dado(bytes(b))
        self.assertEqual(d["Dano"], (1, 6, 11))


if __name__ == "__main__":
    unittest.main()
