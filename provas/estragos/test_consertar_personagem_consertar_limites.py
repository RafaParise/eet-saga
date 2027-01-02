import struct
import unittest

import consertar_personagem as K
import comparar_personagem as C


def cre(grupos, vida=79, nivel=8):
    """ficha com um grupo de memorizacao por lista e um rabo que nao pode mudar"""
    b = bytearray(0x2D4)
    b[:8], b[0x33], b[0x234] = b"CRE V1.0", 1, nivel
    struct.pack_into("<HH", b, 0x24, vida - 5, vida)
    todos = [m for g in grupos for m in g]
    struct.pack_into("<IIII", b, 0x2A8, 0x2D4, len(grupos), 0x2D4 + 16 * len(grupos), len(todos))
    pos = 0
    for g in grupos:
        b += struct.pack("<HHHHII", 0, 9, 9, 2, pos, len(g))
        pos += len(g)
    return bytes(b) + b"".join(m.encode().ljust(8, b"\0") + struct.pack("<I", 1) for m in todos) + b"RABO"


class Testes(unittest.TestCase):
    def test_nome_de_8_bytes_nao_e_truncado_ao_ler_9(self):
        """Nome de magia com 8 chars (sem null nos 8 bytes) expõe o bug de ler e[:9]."""
        # SPCL3210 = 8 chars; no arquivo ocupa 8 bytes sem null; o byte 9 e o primeiro do count (1 = 0x01)
        # C.txt(e[:8]) -> "SPCL3210"; C.txt(e[:9]) -> "SPCL3210\x01" (nao bate com a chave)
        ruim = cre([["SPCL3210", "SPCL3210", "SPCL3210"]], 78)  # 3 copias, deve tirar 2
        bom = cre([["SPCL3210"]])  # 1 copia e o certo
        d = K.defeitos(C.ler_cre(ruim), [C.ler_cre(bom)])
        self.assertIsNotNone(d)
        self.assertEqual(d, ({"SPCL3210": 2}, 1))
        novo = K.consertar(ruim, *d)
        f = C.ler_cre(novo)
        self.assertEqual((f["vida"], f["vida max"], f["memo"]["SPCL3210"]), (74, 79, 1))
        self.assertEqual((len(novo), novo[-4:]), (len(ruim), b"RABO"))

    def test_spin_nunca_e_removido_mesmo_com_nome_de_8_bytes(self):
        """SPIN (poder de historia/raca) nao e mexido, mesmo com nome de 8 bytes."""
        ruim = cre([["SPIN9999", "SPIN9999"]], 78)  # 2 copias de poder de historia
        bom = cre([["SPIN9999"]])  # 1 copia
        d = K.defeitos(C.ler_cre(ruim), [C.ler_cre(bom)])
        self.assertIsNotNone(d)
        self.assertEqual(d, ({}, 1))
        novo = K.consertar(ruim, *d)
        f = C.ler_cre(novo)
        self.assertEqual((f["vida"], f["vida max"], f["memo"]["SPIN9999"]), (74, 79, 2))


if __name__ == "__main__":
    unittest.main()
