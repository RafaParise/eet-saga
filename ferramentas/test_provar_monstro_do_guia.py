import struct

import provar_monstro_do_guia as p


def ficha(vida=200, corpo=1, ops=()):
    b = bytearray(0x2D4)
    struct.pack_into("<h", b, 0x24, vida)
    struct.pack_into("<I", b, 0x28, corpo)
    b[0x33] = 1
    struct.pack_into("<II", b, 0x2C4, len(b), len(ops))
    for op in ops:
        b += struct.pack("<8xI252x", op)
    return bytes(b)


def saves(paralisa=(109,), veneno=200, cura=400):
    luta = {"uvqm": ficha(corpo=7), "uvqg": ficha(corpo=7), "uvqc": ficha(), "uvqa0": ficha(390, ops=paralisa), "uvqa1": ficha(390, ops=[109]), "uvqa2": ficha(390)}
    males = {"uvqm": ficha(veneno, 7), "uvqg": ficha(corpo=7), "uvqc": ficha(185, ops=[25, 109])}
    return [luta, males, males | {"uvqm": ficha(cura, 7)}]


def test_igual_ao_monstro():
    assert all(c for c, _ in p.julgar(saves()))


def test_cada_diferenca_reprova():
    for k in ({"paralisa": ()}, {"veneno": 190}, {"cura": 200}):
        assert [c for c, _ in p.julgar(saves(**k))].count(False) == 1


def test_sem_save_nao_e_prova():
    assert p.julgar(saves()[:2])[0][0] is None


def test_equipe_do_gam():
    f = bytearray(ficha())
    f[0x280:0x284] = b"UVQM"
    g = bytearray(0x28) + bytearray(352)
    struct.pack_into("<II", g, 0x20, 0x28, 1)
    struct.pack_into("<II", g, 0x28 + 4, len(g), len(f))
    assert p.na_equipe(bytes(g + f)) == {"uvqm": bytes(f)}
