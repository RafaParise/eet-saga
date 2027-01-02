import struct
import unittest

import baus_originais as bo


def _are(baus, itens):
    """Monta um .are em memoria: baus = [(nome, posicao, de, n)], itens = bytes brutos (20 bytes cada)."""
    b = bytearray(0x11C + 192 * len(baus))
    for k, (nome, pos, de, n) in enumerate(baus):
        o = 0x11C + 192 * k
        b[o:o + len(nome)] = nome.encode("latin1")
        struct.pack_into("<HH", b, o + 32, pos[0], pos[1])
        struct.pack_into("<II", b, o + 0x40, de, n)
    struct.pack_into("<IHHI", b, 0x70, 0x11C, len(baus), len(itens) // 20, 0x11C + 192 * len(baus))
    return bytes(b) + itens


class TestBausMutacao(unittest.TestCase):

    def test_item_nome_oito_chars_nao_le_nono_byte(self):
        # Estrago: le 9 bytes do item em vez de 8.
        # Item com nome de 8 chars e 9o byte diferente de zero.
        item = b"BOW05ABCX" + b"\0" * 11
        are = _are([("BAU1", (100, 50), 0, 1)], item)
        self.assertEqual(bo.baus(are), [("BAU1", (100, 50), ["BOW05ABC"])])

    def test_dois_itens_espacamento_vinte_nao_vinte_e_um(self):
        # Estrago linha 25: 20*k -> 21*k. O segundo item comeca 1 byte atras.
        # Item0: BOW05 + 15 nulls (20 bytes). Byte 9 = null.
        # Item1: POTN08 + 14 nulls (20 bytes).
        # Com offset errado (21), le o byte 9 de item0 (null) como inicio do item1.
        # Resultado: "" em vez de "POTN08".
        item0 = b"BOW05" + b"\0" * 15
        item1 = b"POTN08" + b"\0" * 14
        are = _are([("BAU1", (100, 50), 0, 2)], item0 + item1)
        self.assertEqual(bo.baus(are), [("BAU1", (100, 50), ["BOW05", "POTN08"])])

    def test_nome_bau_trinta_e_dois_chars_nao_le_byte_da_posicao(self):
        # Estrago: le 33 bytes do nome do bau em vez de 32.
        # Nome com 32 chars; o 33o byte e o primeiro byte da posicao (100 = 'd').
        nome = "A" * 32
        are = _are([(nome, (100, 50), 0, 0)], b"")
        self.assertEqual(bo.baus(are), [(nome, (100, 50), [])])


if __name__ == "__main__":
    unittest.main()
