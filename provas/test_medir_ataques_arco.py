"""os ataques do arco: a tabela, a conta das flechas, a troca do efeito e a leitura do log"""
import struct

import medir_ataques_arco as m
import pytest

TABELA = "2DA V1.0\n0\n   LEVEL1 2 3 4 5 6 7 8 9 10 11 12 13\n0 0 0 0 0 0 0 -1 -1 -1 -1 -1 -1 1\n2 -1 -1 -1 -1 -1 -1 1 1 1 1 1 1 -2\n"


def item(*efs):
    b = bytearray(0x72)
    struct.pack_into("<IHH", b, 0x6A, 0x72, 0, len(efs))
    for op, p1, p2 in efs:
        b += struct.pack("<HBBii", op, 1, 0, p1, p2) + bytes(36)
    return bytes(b)


def le(b):
    return [struct.unpack_from("<HBBii", b, z)[0::3] + struct.unpack_from("<i", b, z + 8) for z in range(0x72, len(b), 48)]


def com(*pilhas):
    b = bytearray(0x2D4)
    struct.pack_into("<II", b, 0x2BC, len(b), len(pilhas))
    for nome, n in pilhas:
        b += nome.encode().ljust(8, b"\0") + struct.pack("<HHHHI", 0, n, 0, 0, 1)
    return bytes(b)


def test_tabela():
    assert [m.da_tabela(TABELA, n, p) for n, p in ((1, 0), (7, 0), (13, 0), (1, 2), (7, 2), (13, 2))] == [0, .5, 1, .5, 1, 1.5]


def test_arco_troca_so_o_efeito_1():
    b = item((7, 9, 21), (7, 9, 20), (1, 2, 1))
    assert le(m.arco(b, 2, 3)) == [(7, 9, 21), (7, 9, 20), (1, 2, 3)]
    assert le(m.arco(b, 2, 1, (-1, 0))) == [(1, -1, 0), (7, 9, 20), (1, 2, 1)]
    with pytest.raises(ValueError):
        m.arco(item((7, 9, 21), (1, 4, 1)))


def test_flechas_do_save():
    assert m.flechas(com(("*ROW01", 70), ("AROW01", 80), ("SW1H01", 5))) == 150
    assert m.flechas(m.com_flechas(com(("AROW01", 0), ("BOW01", 0)))) == m.PILHA
    assert m.por_rodada(com(("AROW01", 80)), com(("AROW01", 52)), 48) == 3.5
    assert m.por_rodada(None, com(("AROW01", 1)), 48) is None


def test_leituras():
    assert m.leituras(["le1 52 59", "le2 51 58", "le3 52 59", "legal"], 2) == [[2, 1, 2], [3.5, 2.5, 3.5]]
    assert m.leituras(["le1 52"], 2) == [[None] * 3] * 2


def test_cabe_na_rua():
    assert all(len(c) <= len(m.LUGARES) for c in m.CASOS.values())


def test_so_guerreiros():
    b, e = m.so_guerreiros(item((7, 9, 21), (1, 2, 1)), 7)
    assert le(b)[:2] == [(7, 9, 21), (1, 2, 1)] and le(b)[2:] == [(177, c, 5) for c in m.GUERREIROS] and struct.unpack_from("<H", b, 0x70)[0] == 12
    assert (len(b) - 0x72) % 48 == 0 and b[0x72 + 96 + 20:].startswith(b"UVARCP") and b[0x72 + 96 + 18] == 100
    assert len(e) == 272 and struct.unpack_from("<IIIii", e, 0x10) == (1, 1, 0, 7, 1)
    assert 4 not in m.GUERREIROS and 5 not in m.GUERREIROS
