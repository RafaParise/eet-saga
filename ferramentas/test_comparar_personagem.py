import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as C  # noqa: E402


def cre(memo, nivel=8):
    b = bytearray(0x2D4)
    b[:8], b[0x33], b[0x234] = b"CRE V1.0", 1, nivel
    struct.pack_into("<HH", b, 0x24, 40, 49)
    struct.pack_into("<II", b, 0x2B0, 0x2D4, len(memo))
    return bytes(b) + b"".join(m.encode().ljust(12, b"\0") for m in memo)


def com_efeitos(*efs):
    """ficha com efeitos v2: (numero do efeito, modo de duracao, magia de origem)"""
    b = bytearray(cre([]))
    struct.pack_into("<II", b, 0x2C4, len(b), len(efs))
    for op, modo, fonte in efs:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        struct.pack_into("<H", e, 0x1C, modo)
        e[0x8C:0x8C + len(fonte)] = fonte.encode()
        b += e
    return C.ler_cre(bytes(b))


def gam(nome, ficha):
    b = bytearray(0x40 + 352)
    struct.pack_into("<II", b, 0x20, 0x40, 1)
    struct.pack_into("<II", b, 0x44, len(b), len(ficha))
    b[0x40 + 0xC0:0x40 + 0xC0 + len(nome)] = nome.encode()
    return bytes(b) + ficha


class Testes(unittest.TestCase):
    def test_le_o_save(self):
        (nome, dentro, f), = C.ler_gam(gam("Fulana", cre(["SPCL321"] * 2)))
        self.assertEqual((nome, dentro, f["vida"], f["vida max"], f["memo"]["SPCL321"]), ("Fulana", True, 40, 49, 2))

    def test_kit_aplicado_de_novo(self):
        a, b = C.ler_cre(cre(["SPCL321"] * 2)), C.ler_cre(cre(["SPCL321"] * 5))
        self.assertEqual(C.quebrado(a, b), {"SPCL321": 3})
        self.assertEqual(C.quebrado(a, a), {})
        self.assertEqual(C.quebrado(a, C.ler_cre(cre(["SPCL321"] * 3, nivel=9))), {})  # subiu de nivel: normal
        self.assertEqual(C.quebrado(a, C.ler_cre(cre(["SPCL321"] * 2 + ["SPWI112"]))), {})  # magia comum: normal

    def test_magia_pronta_alem_das_vagas_e_sobra_e_nao_perda(self):
        def com_vagas(memo, vagas, tipo):
            b = bytearray(cre(memo))
            struct.pack_into("<II", b, 0x2A8, len(b), 1)
            return C.ler_cre(bytes(b) + struct.pack("<HHHHII", 1, vagas, vagas, tipo, 0, len(memo)))["memo"]
        self.assertEqual(com_vagas(["SPWI201"] * 7 + ["SPWI211"] * 7, 6, 1), {"SPWI201": 6, "SPWI211": 6})  # 27/12: Kaira na volta do Vale
        self.assertEqual(com_vagas(["SPWI201"] * 5, 6, 1), {"SPWI201": 5})  # a que falta continua faltando
        self.assertEqual(com_vagas(["SPCL321"] * 5, 1, 2), {"SPCL321": 5})  # poder repetido e defeito, nao sobra

    def test_efeito_passageiro_e_variavel_nao_contam(self):
        a = com_efeitos((101, 9, "KIT"))
        self.assertEqual(C.diferencas(a, com_efeitos((101, 9, "KIT"), (142, 4096, "BENCAO"), (187, 9, ""))), [])

    def test_fonte_nova_nao_e_repeticao(self):
        a = com_efeitos((101, 9, "KIT"))
        self.assertTrue(C.so_fonte_nova(a, com_efeitos((101, 9, "KIT"), (173, 9, "CDIDRPS"))))
        self.assertFalse(C.so_fonte_nova(a, com_efeitos((101, 9, "KIT"), (101, 9, "KIT"))))  # a mesma tabela de novo: quebrou
        self.assertFalse(C.so_fonte_nova(a, com_efeitos((173, 9, "CDIDRPS"))))  # perdeu o que tinha

    def test_poder_de_kit_novo_nao_e_mudanca_mas_repetido_e(self):
        nada, um, dois = C.ler_cre(cre(["SPCL321"])), C.ler_cre(cre(["SPCL321", "UVK2265"])), C.ler_cre(cre(["SPCL321", "UVK2265", "UVK2265"]))
        self.assertTrue(C.so_fonte_nova(nada, um))
        self.assertFalse(C.so_fonte_nova(um, dois))  # a tabela do kit de novo
        self.assertFalse(C.so_fonte_nova(um, nada))


if __name__ == "__main__":
    unittest.main()
