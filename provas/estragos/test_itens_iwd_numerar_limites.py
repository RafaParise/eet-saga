import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_iwd as M


def make_item(textos):
    """Cria um item ITM mínimo com os textos dados."""
    d = bytearray(0x72 + 56)
    d[:8] = b"ITM V1  "
    struct.pack_into("<ii", d, 8, *textos[:2])
    struct.pack_into("<ii", d, 0x50, *textos[2:])
    struct.pack_into("<IHI", d, 0x64, 0x72, 1, len(d))
    return bytes(d)


class TestNumerar(unittest.TestCase):
    def test_numerar_atribui_numeros_a_partir_de_100(self):
        """Prova que numerar começa a numeração em 100, não em 101."""
        item = make_item([1001, 0, 0, 0])
        plano = {"itens": {"x": item}}
        resultado = M.numerar(plano)
        self.assertEqual(resultado[1001], 100)


if __name__ == "__main__":
    unittest.main()
