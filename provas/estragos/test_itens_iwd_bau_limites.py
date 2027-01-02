import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_iwd as M


def make_are_with_baus(baus):
    """Cria um arquivo ARE minimo com baus nas posicoes dadas."""
    d = bytearray(0x11C)
    d[:8] = b"AREAV1.0"
    itens, tab = b"", b""
    for x, y, v in baus:
        b = bytearray(192)
        struct.pack_into("<HH", b, 0x20, x, y)
        struct.pack_into("<II", b, 0x40, len(itens) // 20, len(v))
        tab += b
        itens += b"".join(i.encode().ljust(20, b"\0") for i in v)
    struct.pack_into("<IHHI", d, 0x70, len(d), len(baus), len(itens) // 20, len(d) + len(tab))
    return bytes(d) + tab + itens


class TestBug1MultipleBaus(unittest.TestCase):
    """Testa bug na linha 187: range(o, o + 192 * n, 192) vs range(o, o + 192 + n, 192).
    Com 3 baus, o buggy so verifica os 2 primeiros e pula o terceiro."""

    def test_bau_encontra_terceiro_de_tres_baus(self):
        """Com 3 baus, o bau do terceiro deve ser encontrado apenas com a correcao."""
        are_data = make_are_with_baus([(1, 2, ["aaa"]), (3, 4, ["bbb"]), (5, 6, ["ccc", "ddd"])])
        resultado = M.bau(are_data, 5, 6)
        self.assertEqual(resultado, ["ccc", "ddd"])


class TestBug2EightBytes(unittest.TestCase):
    """Testa bug na linha 190: +8 vs +9 no slice.
    O correto retorna 8 bytes por item; o buggy retorna 9 bytes (um a mais).
    Com um nome de 9 caracteres, os slices diferem."""

    def test_bau_retorna_exatamente_8_bytes(self):
        """O bau deve retornar items com exatamente 8 bytes cada."""
        are_data = make_are_with_baus([(1, 2, ["aaaaaaaaa"])])
        resultado = M.bau(are_data, 1, 2)
        self.assertEqual(resultado, ["aaaaaaaa"])


if __name__ == "__main__":
    unittest.main()
