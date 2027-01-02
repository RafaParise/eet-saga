import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_personagem as K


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


class TesteMutante(unittest.TestCase):
    def test_fichas_conta_todos_criados(self):
        """Prova que linha 34: range usa passo 352, nao 353"""
        c1 = cre([["SPCL321"], ["SPCL321"]], vida=78)
        c2 = cre([["SPCL321"], ["SPCL321"]], vida=78)
        # save com 2 criados: tabela em 0x40, cada criado tem 352 bytes
        # o = 0x40, n = 2
        # criado 1 em r=0x40: co,ct em r+4=0x44, nome em r+0xC0=0x100
        # criado 2 em r=0x40+352=0x1A0: co,ct em r+4=0x1A4, nome em r+0xC0=0x260
        b = bytearray(0x40 + 352 * 2 + len(c1) + len(c2))
        struct.pack_into("<II", b, 0x20, 0x40, 2)
        # criado 1
        co1 = 0x40 + 352 * 2
        ct1 = len(c1)
        struct.pack_into("<II", b, 0x44, co1, ct1)
        b[0x100:0x120] = b"Fulana\x00" * 4  # 32 bytes de nome
        # criado 2
        co2 = co1 + len(c1)
        ct2 = len(c2)
        struct.pack_into("<II", b, 0x1A4, co2, ct2)
        b[0x260:0x280] = b"Outra\x00" * 6  # 32 bytes de nome
        # fichas CRE
        b[co1:co1+len(c1)] = c1
        b[co2:co2+len(c2)] = c2
        g = bytes(b)
        fichas_certas = K.fichas(g)
        self.assertEqual(len(fichas_certas), 2)
        self.assertEqual(fichas_certas[0][0], "Fulana")
        self.assertEqual(fichas_certas[1][0], "Outra")

    def test_nome_slice_correto(self):
        """Prova que linha 36: slice usa r + 0xE0, nao r - 0xE0"""
        c = cre([["SPCL321"]], vida=78)
        g = bytearray(0x40 + 352 + len(c))
        struct.pack_into("<II", g, 0x20, 0x40, 1)
        co = 0x40 + 352 * 1
        struct.pack_into("<II", g, 0x44, co, len(c))
        g[0x100:0x120] = b"Fulana\x00" * 4
        g[co:co+len(c)] = c
        g = bytes(g)
        fichas_certas = K.fichas(g)
        self.assertEqual(len(fichas_certas), 1)
        self.assertEqual(fichas_certas[0][0], "Fulana")

    def test_nome_slice_valor_fixo(self):
        """Prova que linha 36: slice usa r + 0xE0 (32 bytes), nao r + 225 (33 bytes)"""
        # nome de 32 chars sem \0, e byte em r+0xE0 nao \0
        # slice certo: 32 bytes -> nome de 32 chars
        # slice estragado: 33 bytes -> nome de 33 chars (inclui byte extra)
        nome_32 = "A" * 32
        c = cre([["SPCL321"]], vida=78)
        g = bytearray(0x40 + 352 + len(c))
        struct.pack_into("<II", g, 0x20, 0x40, 1)
        co = 0x40 + 352 * 1
        struct.pack_into("<II", g, 0x44, co, len(c))
        # nome: 32 bytes em 0x100-0x11F, sem \0
        g[0x100:0x120] = nome_32.encode("latin-1")
        # byte em 0x120 (r+0xE0) = 0x41 ('A') nao \0
        g[0x120] = 0x41
        g[co:co+len(c)] = c
        g = bytes(g)
        fichas_certas = K.fichas(g)
        # Com slice certo (32 bytes): nome = "A"*32
        # Com slice estragado (33 bytes): nome = "A"*33
        self.assertEqual(len(fichas_certas), 1)
        self.assertEqual(fichas_certas[0][0], "A" * 32)

    def test_condicao_nome_e_ct(self):
        """Prova que linha 37: if nome and ct, nao if nome ou ct"""
        # Criar um criado sem ct (ct=0) - o fichas() nao o inclui
        c = bytearray(0x2D4)
        c[:8], c[0x33], c[0x234] = b"CRE V1.0", 1, 8
        struct.pack_into("<HH", c, 0x24, 74, 79)
        struct.pack_into("<IIII", c, 0x2A8, 0x2D4, 0, 0x2D4, 0)
        c += b"RABO"
        # save com um criado sem memoria (ct=0)
        b = bytearray(0x40 + 352)
        struct.pack_into("<II", b, 0x20, 0x40, 1)
        struct.pack_into("<II", b, 0x44, 0x100, 0)  # ct=0
        b[0x100:0x100+len(c)] = c
        g = bytes(b)
        fichas_certas = K.fichas(g)
        # Com "and", nao deve incluir criado sem ct
        self.assertEqual(len(fichas_certas), 0)


if __name__ == "__main__":
    unittest.main()
