"""Prova que o estrago na linha 40 (k <= len(d)) e detectado."""
import struct
import unittest

import baus_originais as bo


def area(*baus):
    b, itens = bytearray(0x11C + 192 * len(baus)), []
    for k, (nome, lista) in enumerate(baus):
        o = 0x11C + 192 * k
        b[o:o + len(nome)] = nome.encode()
        struct.pack_into("<HH", b, o + 32, 100 * k, 50)
        struct.pack_into("<II", b, o + 0x40, len(itens), len(lista))
        itens += lista
    struct.pack_into("<IHHI", b, 0x70, 0x11C, len(baus), len(itens), len(b))
    return bytes(b) + b"".join(i.encode().ljust(20, b"\0") for i in itens)


class TestEstragoLinha40(unittest.TestCase):
    def test_mais_baus_em_antes_que_em_depois_reprova_estrago(self):
        antes = area(("Mesa", ["bow05"]), ("Caixa", ["potn08"]))
        depois = area(("Outro", []))
        assert bo.perdas(antes, depois) == [("BOW05", 1, ["Mesa"]), ("POTN08", 1, ["Caixa"])]


if __name__ == "__main__":
    unittest.main()
