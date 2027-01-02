import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_iwd as M


def cre(o, n, nomes):
    """CRE minima com n itens de 8 bytes a partir do offset o."""
    d = bytearray(max(o + 20 * n, 0x2BC + 8))
    struct.pack_into("<II", d, 0x2BC, o, n)
    for k, nome in enumerate(nomes):
        bloco = bytearray(20)
        bloco[:8] = nome.encode().ljust(8, b"\0")
        d[o + 20 * k:o + 20 * k + 20] = bloco
    return bytes(d)


class LeitorFalso:
    def __init__(self, arqs):
        self.a = arqs

    def ler(self, n, e):
        return self.a.get((n, e), b"")


class Testes(unittest.TestCase):
    def test_itens_da_cre_devolve_todos_os_itens_da_creatura(self):
        d = cre(0x100, 2, ["ITEM0001", "ITEM0002"])
        self.assertEqual(M.itens_da_cre(d), ["item0001", "item0002"])


if __name__ == "__main__":
    unittest.main()
