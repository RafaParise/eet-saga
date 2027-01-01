"""test_cores_que_fecham.py - o leitor ve o defeito posto de proposito nos quatro tipos de arquivo, e nao acusa o certo"""
import struct

import cores_que_fecham as c


def item(op, a, b):
    d = bytearray(0x72 + 48)
    d[:8] = b"ITM V1  "
    struct.pack_into("<I", d, 0x6A, 0x72)
    struct.pack_into("<HBBII", d, 0x72, op, 1, 2, a, b)
    return bytes(d)


def ficha(op, a, b, v2):
    d = bytearray(0x2D4)
    d[:8], d[0x33] = b"CRE V1.0", v2
    struct.pack_into("<II", d, 0x2C4, 0x2D4, 1)
    e = bytearray(264 if v2 else 48)
    if v2:
        struct.pack_into("<I", e, 8, op)
        struct.pack_into("<II", e, 0x14, a, b)
    else:
        struct.pack_into("<HBBII", e, 0, op, 1, 2, a, b)
    return bytes(d + e)


def efeito(op, a, b):
    d = bytearray(272)
    d[:8] = b"EFF V2.0"
    struct.pack_into("<I", d, 0x10, op)
    struct.pack_into("<II", d, 0x1C, a, b)
    return bytes(d)


def test_ve_o_defeito_em_cada_tipo():
    for d, t in ((item(7, 30, 0x07), "itm"), (efeito(7, 30, 0x07), "eff"), (ficha(7, 30, 0x07, 1), "cre"), (ficha(7, 30, 0x07, 0), "cre")):
        assert c.ruins(c.efeitos(d, t), 256) == [(7, 30, 7)], t


def test_o_que_passa_e_o_que_nao():
    assert not c.ruins([(7, 30, 0x14), (9, 1 << 24, 0x300FF), (50, 5, 0x36), (99, 0, 0x77)], 256)  # a velocidade mora no terceiro byte; 99 nao e cor
    assert c.ruins([(7, 120, 0), (8, 0, 0x17), (52, 0, 0x40)], 116) == [(7, 120, 0), (8, 0, 0x17), (52, 0, 0x40)]
