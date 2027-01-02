import unittest
import struct
import conferir_foruns as f


def criar_spl_valido():
    """Cria um arquivo .spl mínimo e válido com 1 efeito (opcode 48) no final do arquivo."""
    header = bytearray(112)
    struct.pack_into("<I", header, 0x6A, 112)
    struct.pack_into("<H", header, 0x6E, 1)
    effect = bytearray(48)
    struct.pack_into("<H", effect, 0, 48)
    return bytes(header + effect)


def criar_spl_dois_efeitos():
    """Cria um arquivo .spl com 2 efeitos."""
    header = bytearray(112)
    struct.pack_into("<I", header, 0x6A, 112)
    struct.pack_into("<H", header, 0x6E, 2)
    effect1 = bytearray(48)
    struct.pack_into("<H", effect1, 0, 48)
    effect2 = bytearray(48)
    struct.pack_into("<H", effect2, 0, 123)
    return bytes(header + effect1 + effect2)


class TestEfeitosSpl(unittest.TestCase):
    def test_efeitos_spl_um_efeito_no_final(self):
        """Pega estragos 1, 3, 4: índice [1] no offset, range -48, índice [1] no efeito."""
        spl = criar_spl_valido()
        self.assertEqual(f.efeitos_spl(spl), [48])

    def test_efeitos_spl_dois_efeitos(self):
        """Pega estrago 2: offset 107 lê byte do número de efeitos."""
        spl = criar_spl_dois_efeitos()
        self.assertEqual(f.efeitos_spl(spl), [48, 123])


if __name__ == "__main__":
    unittest.main()
