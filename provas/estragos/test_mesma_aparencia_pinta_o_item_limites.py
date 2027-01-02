import struct
import unittest

import mesma_aparencia as m


def make_itm(tamanho, header=b"ITM V1  ", ops=None):
    """ITM com 'tamanho' bytes, 'header' e ops de PINTA no offset 0x72."""
    b = bytearray(tamanho)
    b[:8] = header
    struct.pack_into("<I", b, 0x6A, 0x72)
    struct.pack_into("<HH", b, 0x6E, 0, len(ops) if ops else 0)
    if ops:
        for i, o in enumerate(ops):
            struct.pack_into("<H", b, 0x72 + 48 * i, o)
    return bytes(b)


class TestPintaOItemContraEstragos(unittest.TestCase):
    def test_cabecalho_invalido_com_tamanho_suficiente_retorna_vazio(self):
        # linha certa: header errado -> set() (curto-circuito do 'or')
        # estrago 'or' virou 'and': header errado E 162 < 114 é falso -> processa e acha op 7 -> {'cor'}
        self.assertEqual(m.pinta_o_item(make_itm(162, header=b"XXXXXXXX", ops=[7])), set())


if __name__ == "__main__":
    unittest.main()
