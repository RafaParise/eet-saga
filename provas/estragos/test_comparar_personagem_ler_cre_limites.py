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


def com_efeitos_v1(*efs):
    """ficha com efeitos v1 (48 bytes cada, v2=0)"""
    b = bytearray(cre([]))
    b[0x33] = 0
    struct.pack_into("<II", b, 0x2C4, len(b), len(efs))
    for op, modo, fonte in efs:
        e = bytearray(48)
        struct.pack_into("<H", e, 0, op)
        struct.pack_into("<i", e, 4, 0)
        e[0xC] = modo
        if fonte:
            e[0x14:0x14 + len(fonte)] = fonte.encode()
        b += e
    return C.ler_cre(bytes(b))


def cre_com_sabe(nomes):
    """CRE com kn nomes de magia armazenados a partir do offset ko (apos o cabecalho)."""
    ko = 0x2D4
    b = bytearray(0x2D4)
    b[:8], b[0x33], b[0x234] = b"CRE V1.0", 1, 8
    struct.pack_into("<HH", b, 0x24, 40, 49)
    struct.pack_into("<II", b, 0x2A0, ko, len(nomes))
    struct.pack_into("<II", b, 0x2B0, 0, 0)
    struct.pack_into("<II", b, 0x2C4, 0, 0)
    dados = b"".join(n.encode().ljust(12, b"\0") for n in nomes)
    b.extend(dados)
    return bytes(b)


def cre_com_interno(texto, ko=65):
    """CRE com texto de 32 bytes em 0x280 e byte 672 diferente de zero."""
    b = bytearray(cre([]))
    dados = texto.encode("latin-1")
    b[0x280:0x280 + len(dados)] = dados
    struct.pack_into("<II", b, 0x2A0, ko, 0)
    return bytes(b)


class Testes(unittest.TestCase):
    def test_ler_cre_le_nome_da_posicao_certa(self):
        # linha 44: ko + 12*i le o nome; ko + 12 + i + 8 no fim faz slice vazio para i>=2
        f = C.ler_cre(cre_com_sabe(["AAAA", "BBBB", "CCCC"]))
        self.assertEqual(f["sabe"], {"AAAA": 1, "BBBB": 1, "CCCC": 1})

    def test_efeito_v1_nao_estoura_indice(self):
        # linha 50: [1] em unpack de 1 elemento gera IndexError com v2=0
        f = com_efeitos_v1((101, 9, "KIT"))
        self.assertEqual(f["efeitos"], {(101, 0, "KIT"): 1})

    def test_efeito_conta_uma_vez(self):
        # linha 53: += 1 conta o efeito uma vez; += 2 duplica
        f = com_efeitos((101, 9, "KIT"))
        self.assertEqual(f["efeitos"], {(101, 0, "KIT"): 1})

    def test_interno_le_32_bytes_nao_33(self):
        # linha 55: 0x2A0 (672) le 32 bytes; 673 le um byte a mais
        f = C.ler_cre(cre_com_interno("A" * 32))
        self.assertEqual(f["interno"], "A" * 32)


if __name__ == "__main__":
    unittest.main()
