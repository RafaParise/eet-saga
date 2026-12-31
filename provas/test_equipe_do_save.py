"""equipe_do_save.py sem jogo: a ordem da equipe, o que se veste e o que se leva, e as magias preparadas"""
import struct

import equipe_do_save as e


def ficha():
    f = bytearray(0x2D4)
    lug = len(f)
    v = [0xFFFF] * 40
    v[0], v[18] = 1, 0
    f += struct.pack("<40H", *v)
    o = len(f)
    f += b"".join(struct.pack("<8sHHHHI", n, 0, q, 0, 0, 1) for n, q in ((b"potn52", 3), (b"HELM01", 1)))
    struct.pack_into("<III", f, 0x2B8, lug, o, 2)
    om = len(f)
    f += struct.pack("<HHHHII", 0, 2, 2, 1, 0, 2)
    oq = len(f)
    f += struct.pack("<8sI", b"SPWI112", 1) * 2
    struct.pack_into("<4I", f, 0x2A8, om, 1, oq, 2)
    return bytes(f)


def test_veste_leva_e_magias():
    assert e.itens(ficha()) == ([("HELM01", 1)], [("POTN52", 3)])
    assert e.preparadas(ficha()) == {"SPWI112": 2}


def test_equipe_sai_na_ordem_da_barra_e_nao_na_do_arquivo():
    f, g = ficha(), bytearray(0xB4)
    struct.pack_into("<II", g, 0x20, len(g), 2)
    ini = len(g) + 2 * 0x160
    for ordem, nome in ((1, b"B"), (0, b"A")):
        r = bytearray(0x160)
        struct.pack_into("<HII", r, 2, ordem, ini, len(f))
        r[0xC0:0xC1] = nome
        g += r
    assert [n for n, _ in e.equipe(bytes(g) + f)] == ["A", "B"]
