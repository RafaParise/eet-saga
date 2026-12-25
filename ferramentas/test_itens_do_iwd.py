import struct

import itens_do_iwd as d


def itm(vel, dados, lados, forca=9, golpes=1):
    b = bytearray(0x72 + 56 * golpes)
    b[:8] = b"ITM V1  "
    struct.pack_into("<IH", b, 0x64, 0x72, golpes)
    struct.pack_into("<H", b, 0x26, forca)
    for i in range(golpes):
        b[0x72 + 56 * i + 0x12], b[0x72 + 56 * i + 0x16], b[0x72 + 56 * i + 0x18] = vel, lados, dados
    return bytes(b)


def test_copia_golpe_a_golpe():
    certo, mudou, alheio = d.acertar(itm(5, 2, 4, golpes=2), itm(8, 5, 4, golpes=2), itm(5, 2, 4, golpes=2))
    assert certo == itm(8, 5, 4, golpes=2) and len(mudou) == 4 and not alheio


def test_nao_desfaz_outro_mod():
    certo, mudou, alheio = d.acertar(itm(3, 2, 4), itm(8, 2, 4), itm(5, 2, 4))
    assert certo == itm(3, 2, 4) and not mudou and alheio == [("Velocidade", 0, 3, 8)]


def test_resto_fica_igual():
    b = bytearray(itm(5, 2, 4))
    b[0x3A:0x3E] = b"ICON"
    certo, _, _ = d.acertar(bytes(b), itm(8, 2, 4), bytes(b))
    assert certo[0x3A:0x3E] == b"ICON" and certo[0x72 + 0x12] == 8


def test_golpes_diferentes_nao_mexe():
    assert d.acertar(itm(5, 2, 4), itm(8, 5, 4, golpes=2), itm(5, 2, 4))[1] == []
