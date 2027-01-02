import unittest
import matriz_mods as M

class TestMutacoes(unittest.TestCase):
    # Mutation 1: Line 51 (a + nome <= len(d)) -> (a - nome <= len(d))
    def test_mutacao_1_are_bounds_check(self):
        d = bytearray(300)
        d[:8] = b"AREAV1.0"
        M.struct.pack_into("<IH", d, 0x54, 280, 1)
        d[280:300] = b"X" * 20
        res = M.so_recursos(bytes(d), "are")
        self.assertEqual(res[280:300], b"X" * 20)

    # Mutation 2: Line 53 (ext == "cre" and d[:8] == b"CRE V1.0") -> (ext == "cre" or d[:8] == b"CRE V1.0")
    def test_mutacao_2_cre_or_check(self):
        d = bytearray(b"NOTACRE1" + b"Y" * 1000)
        d[0x280:0x2A0] = b"Y" * 32
        res = M.so_recursos(bytes(d), "cre")
        self.assertEqual(res[0x280:0x2A0], b"Y" * 32)

    # Mutation 3: Line 53 (ext == "cre" and d[:8] == b"CRE V1.0") -> (ext == "cre" and d[:8] != b"CRE V1.0")
    def test_mutacao_3_cre_ne_check(self):
        d = bytearray(b"CRE V1.0" + b"Z" * 1000)
        d[0x280:0x2A0] = b"Z" * 32
        res = M.so_recursos(bytes(d), "cre")
        self.assertEqual(res[0x280:0x2A0], b"\0" * 32)

    # Mutation 4: Line 54 (d[0x280:0x2A0] = bytes(32)) -> (d[0x280:673] = bytes(32))
    def test_mutacao_4_cre_clear_range(self):
        # Correto: d[640:672] = 32 nulos, tamanho mantido.
        # Estragado: d[640:673] = 32 nulos em 33 posicoes -> array encolhe 1 byte.
        d = bytearray(b"CRE V1.0" + b"V" * 700)
        res = M.so_recursos(bytes(d), "cre")
        self.assertEqual(len(res), 708)
        self.assertEqual(res[0x280:0x2A0], b"\0" * 32)

if __name__ == "__main__":
    unittest.main()
