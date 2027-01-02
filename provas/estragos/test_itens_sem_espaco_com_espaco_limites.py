import struct
import unittest

import itens_sem_espaco as m


def ficha(itens, espacos):
    """itens = [(nome, bits)]; espacos = {espaco: lugar na lista}"""
    d = bytearray(0x2d4)
    d[:8] = b"CRE V1.0"
    its = len(d)
    for n, b in itens:
        d += n.encode().ljust(8, b"\0") + bytes(8) + struct.pack("<I", b)
    struct.pack_into("<III", d, 0x2b8, len(d), its, len(itens))
    return bytes(d + struct.pack("<40h", *[espacos.get(i, -1) for i in range(40)]))


class TestComEspaco(unittest.TestCase):
    def test_estrago_linha44_or_por_and_cabecalho_valido_mas_tamanho_curto(self):
        # linha 44 certa: 'or' -> retorna set() quando cabecalho OK e tamanho < 0x2d4
        # linha 44 estragada: 'and' -> nao retorna, segue lendo o lixo
        d = bytearray(712)
        d[:8] = b"CRE V1.0"
        struct.pack_into("<III", d, 0x2b8, 8, 0, 1)
        d[8:10] = b"\x00\x00"
        self.assertEqual(m.com_espaco(bytes(d)), set())

    def test_estrago_linha47_maior_por_igual_its_exatamente_no_fim(self):
        # linha 47 certa: '>' -> its + 20*n == len(d) nao retorna set(), le o item
        # linha 47 estragada: '>=' -> retorna set()
        d = bytearray(744)
        d[:8] = b"CRE V1.0"
        struct.pack_into("<38h", d, 8, 0, *([-1] * 37))
        struct.pack_into("<III", d, 0x2b8, 8, 724, 1)
        d[724:732] = b"ITEM01\0\0"
        self.assertEqual(m.com_espaco(bytes(d)), {"ITEM01"})

    def test_estrago_linha47_or_por_and_its_passa_do_fim(self):
        # linha 47 certa: 'or' -> esp valido mas its fora do fim retorna set()
        # linha 47 estragada: 'and' -> nao retorna, le o item em its
        d = bytearray(919)
        d[:8] = b"CRE V1.0"
        struct.pack_into("<III", d, 0x2b8, 8, 900, 1)
        d[8:10] = b"\x00\x00"
        d[900:908] = b"ITEM01\0"
        self.assertEqual(m.com_espaco(bytes(d)), set())

    def test_estrago_linha49_indice_erro_na_slice(self):
        # linha 49 certa: its + 20*i -> le cada item no seu lugar
        # linha 49 estragada: its + 20 + i -> descola a leitura, perde o primeiro item
        d = ficha([("ITEM01", 0), ("ITEM02", 0)], {0: 0, 1: 1})
        self.assertEqual(m.com_espaco(d), {"ITEM01", "ITEM02"})


if __name__ == "__main__":
    unittest.main()
