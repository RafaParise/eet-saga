"""test_novo.py passa na ferramenta certa e reprova as estragadas?"""
import struct
import unittest

import faixas_certas as fc


def feitico(*efs):
    """um .spl com uma habilidade e os efeitos (opcode, maximo, minimo, salvamento)"""
    b = bytearray(0x72 + 0x28 + 48 * len(efs))
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x9A, 0, 0)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efs), 0)
    for k, (op, mx, mn, sv) in enumerate(efs):
        struct.pack_into("<H", b, 0x9A + 48 * k, op)
        struct.pack_into("<iiI", b, 0x9A + 48 * k + 0x1C, mx, mn, sv)
    return bytes(b)


class TestEstragos(unittest.TestCase):
    def test_estrago_or_para_and(self):
        """Prova que o 'or' na linha 37 é necessário: com 'and' o desvio falha quando q>=2 mas opcodes errados.
        
        Caso: q=4, opcodes=[326, 321, 318, 318]. Os dois primeiros [326, 321] NAO estao em [326,324] ou [326,318].
        - Original (or): q<2=False, lista_nao_esta=True -> False or True = True -> retorna ""
        - Estragado (and): q<2=False, lista_nao_esta=True -> False and True = False -> continua, extrai nomes -> retorna "outrono"
        """
        b = bytearray(feitico((326, 0, 0, 0), (321, 0, 0, 0), (318, 0, 0, 0), (318, 0, 0, 0)))
        # Efeito 0: offset 0x9A+0x14=0xAE = "OUTRONO" (outro)
        # Efeito 1: offset 0x9A+48+0x14=0xCA+0x14=0xDE = "IWIN991" (este)
        b[0xAE:0xAE+8] = b"OUTRONO\x00"
        b[0xDE:0xDE+8] = b"IWIN991\x00"
        # Com o codigo original (or), deve retornar ""
        self.assertEqual(fc.desvio(bytes(b)), "")

    def test_estrago_indices_0_1_para_0_2(self):
        """Prova que os indices (0, 1) na linha 37 sao necessarios: com (0, 2) o desvio falha quando o terceiro opcode differ.
        
        Caso: q=4, opcodes=[326, 324, 321, 318]. 
        - Original (0,1): lista=[326, 324] esta nos pares -> if False -> continua -> este="iwin991", outro="outrono" -> retorna "outrono"
        - Estragado (0,2): lista=[326, 321] NAO esta nos pares -> if True -> retorna ""
        """
        b = bytearray(feitico((326, 0, 0, 0), (324, 0, 0, 0), (321, 0, 0, 0), (318, 0, 0, 0)))
        # Efeito 0: offset 0x9A+0x14=0xAE = "OUTRONO" (outro)
        # Efeito 1: offset 0x9A+48+0x14=0xCA+0x14=0xDE = "IWIN991" (este)
        b[0xAE:0xAE+8] = b"OUTRONO\x00"
        b[0xDE:0xDE+8] = b"IWIN991\x00"
        # Com o codigo original (0,1), deve retornar "outrono"
        self.assertEqual(fc.desvio(bytes(b)), "outrono")


if __name__ == "__main__":
    unittest.main()
