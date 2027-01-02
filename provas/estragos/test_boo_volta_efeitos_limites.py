import unittest
import struct
import boo_volta as b

def criar_spl(cab, ef, n, i0, efeitos_dados, extra=None):
    tamanho = max(cab + 34, ef + 48 * (i0 + n))
    if extra:
        tamanho = max(tamanho, max(extra.keys()) + 1)
    b_arr = bytearray(tamanho)
    struct.pack_into("<IHI", b_arr, 0x64, cab, 0, ef)
    struct.pack_into("<HH", b_arr, cab + 0x1E, n, i0)
    for i, (opcode, res) in enumerate(efeitos_dados):
        pos = ef + 48 * i
        struct.pack_into("<H", b_arr, pos, opcode)
        res_bytes = res.encode("latin1")[:8]
        b_arr[pos + 0x14 : pos + 0x14 + len(res_bytes)] = res_bytes
    if extra:
        for offset, valor in extra.items():
            b_arr[offset] = valor
    return bytes(b_arr)

class TestEfeitos(unittest.TestCase):
    def test_efeitos_basico(self):
        efs = [(206, "test")]
        b_spl = criar_spl(110, 150, 1, 0, efs)
        self.assertEqual(b.efeitos(b_spl), [(206, "test")])

    def test_estrago_linha_77_slice_fim(self):
        # slice fim: 49*i em vez de 48*i -> para i=1 inclui um byte extra no recurso
        efs = [(206, "test"), (122, "abcdefgh")]
        # byte extra na posicao ef + 49*1 + 0x1C - 1 = 150 + 49 + 28 - 1 = 226
        b_spl = criar_spl(110, 150, 2, 0, efs, extra={226: 0x41})
        self.assertEqual(b.efeitos(b_spl), [(206, "test"), (122, "abcdefgh")])

if __name__ == "__main__":
    unittest.main()
