import struct

import provar_kits_jogo as k


def spl(niveis):
    """uma forma por nivel; cada uma com um efeito 44 (+6) e um texto"""
    ho, eo = 0x72, 0x72 + 40 * len(niveis)
    b = bytearray(eo + 96 * len(niveis))
    struct.pack_into("<IHI", b, 0x64, ho, len(niveis), eo)
    for i, n in enumerate(niveis):
        struct.pack_into("<H", b, ho + 40 * i + 0x10, n)
        struct.pack_into("<HH", b, ho + 40 * i + 0x1E, 2, 2 * i)
        struct.pack_into("<HHii", b, eo + 96 * i, 44, 2, n, 0)
        struct.pack_into("<HHii", b, eo + 96 * i + 48, 139, 2, 5, 0)
    return bytes(b)


def ficha(efeitos, vida=21, arma=b""):
    b = bytearray(0x2D4 + 264 * len(efeitos)) + bytearray(arma)
    b[0x33] = 1
    struct.pack_into("<H", b, 0x24, vida)
    struct.pack_into("<II", b, 0x2C4, 0x2D4, len(efeitos))
    for i, (m, op, p1) in enumerate(efeitos):
        o = 0x2D4 + 264 * i
        struct.pack_into("<H", b, o + 8, op)
        struct.pack_into("<ii", b, o + 0x14, p1, 0)
        b[o + 0x8C:o + 0x8C + len(m)] = m.encode()
    return bytes(b)


def test_a_forma_e_a_do_nivel():
    assert k.pedidos(spl([1, 9, 10, 11])) == {(44, 10, 0)}


def test_conferir():
    m = {"UVK2264": spl([1]), "UVK2270": spl([1])}
    logo = {k.QUEM: ficha([], arma=b"UVK2270"), k.ALVO: ficha([("UVK2264", 44, 1)])}
    golpe = {k.ALVO: ficha([("UVK2270", 44, -2), ("UVK2270", 15, -2)])}
    assert k.conferir(m, logo, golpe) == []
    assert len(k.conferir(m, {k.QUEM: ficha([("UVK2264", 44, 1)]), k.ALVO: ficha([], vida=1)}, {k.ALVO: ficha([])})) == 5
