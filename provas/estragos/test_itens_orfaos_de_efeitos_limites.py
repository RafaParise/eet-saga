import struct
import unittest

import itens_orfaos as io_


class TestDeEfeitosMutations(unittest.TestCase):
    """Testes que expõem as mutações em de_efeitos."""

    def test_eff_tamanho_exato_0x38_mutation_linha59(self):
        """Linha 59: len(d) >= 0x38 vs >= 57.
        EFF V2.0 com exatamente 56 bytes (0x38): original aceita, mutada rejeita."""
        d = bytearray(0x38)
        d[8:16] = b"EFF V2.0"
        struct.pack_into("<I", d, 0x10, 122)  # CRIA_ITEM opcode
        d[0x30:0x38] = b"POCAO\0\0\0"
        criaturas, mochila, mao = io_.de_efeitos(bytes(d), "eff")
        self.assertEqual(mochila, {"pocao"})

    def test_eff_resource_offset_mutation_linha60(self):
        """Linha 60: res(d[0x30:0x38]) vs res(d[49:0x38]).
        Resource começa em 0x30 (48), mutada lê de 49 (pula primeiro byte)."""
        d = bytearray(0x38)
        d[8:16] = b"EFF V2.0"
        struct.pack_into("<I", d, 0x10, 122)  # CRIA_ITEM
        d[0x30:0x38] = b"XPOCAO\0\0"
        criaturas, mochila, mao = io_.de_efeitos(bytes(d), "eff")
        self.assertEqual(mochila, {"xpocao"})

    def test_spl_tamanho_exato_0x72_mutation_linha61(self):
        """Linha 61: len(d) >= 0x72 vs > 0x72.
        SPL/ITM com exatamente 114 bytes (0x72) e offset o=64: original processa efeito, mutada ignora."""
        d = bytearray(0x72)
        struct.pack_into("<I", d, 0x6A, 0x40)  # o = 64, dentro do header
        struct.pack_into("<H", d, 0x40, 122)   # opcode CRIA_ITEM em p=64
        d[0x54:0x5C] = b"POCAO\0\0\0"           # resource em p+0x14=84..p+0x1C=92
        criaturas, mochila, mao = io_.de_efeitos(bytes(d), "spl")
        self.assertEqual(mochila, {"pocao"})

    def test_spl_resource_slice_mutation_linha63(self):
        """Linha 63: res(d[p+0x14:p+0x1C]) vs res(d[p+0x14:p+29]).
        Resource de 8 bytes sem null, byte 9 nao nulo: original lê 8, mutada lê 9."""
        d = bytearray(0x72 + 48)
        struct.pack_into("<I", d, 0x6A, 0x72)   # efeitos começam em 0x72
        struct.pack_into("<H", d, 0x72, 111)    # opcode 111 (arma na mão) em p=0x72
        d[0x86:0x8E] = b"ESPADALO"              # resource em p+0x14=0x86..p+0x1C=0x8E (8 bytes)
        d[0x8E] = ord("X")                      # byte 9 (p+0x1C) nao nulo
        criaturas, mochila, mao = io_.de_efeitos(bytes(d), "spl")
        self.assertEqual(mao, {"espadalo"})


if __name__ == "__main__":
    unittest.main()
