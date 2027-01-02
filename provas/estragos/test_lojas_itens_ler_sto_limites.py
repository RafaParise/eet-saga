import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lojas_itens as li  # noqa: E402


class LerStoMutante(unittest.TestCase):
    def test_ler_sto_dois_itens_ordem_correta(self):
        """Com 2 itens, o offset certo avança 28 bytes por item; o estragado recua e lê lixo."""
        # STO com 2 itens: AX1H04 (estoque 3, infinito) e DAGG05 (estoque 1, finito)
        d = bytearray(0x9C + 2 * 28)
        d[:8] = b"STORV1.0"
        struct.pack_into("<Ii", d, 8, 0, 77)           # tipo=loja, nome=77
        struct.pack_into("<II", d, 0x34, 0x9C, 2)      # offset=0x9C, n=2
        # item 0 em 0x9C
        d[0x9C:0x9C+8] = b"AX1H04\0\0"
        struct.pack_into("<II", d, 0x9C + 20, 3, 1)
        # item 1 em 0x9C + 28 = 0xB8
        d[0xB8:0xB8+8] = b"DAGG05\0\0"
        struct.pack_into("<II", d, 0xB8 + 20, 1, 0)

        tipo, nome, itens = li.ler_sto(bytes(d))
        self.assertEqual(tipo, 0)
        self.assertEqual(nome, 77)
        self.assertEqual(itens, [("ax1h04", 3, True), ("dagg05", 1, False)])


if __name__ == "__main__":
    unittest.main()
