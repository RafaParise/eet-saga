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


def test_decisao_nossa_fica_so_no_valor_decidido():
    """30/12: o 2420 baixa a Besta Pesada da Velocidade +2 de acerto +4 para +2, que e o mesmo +2 trazido pelo iwd1_eet: a trava nao a via"""
    ruim = itm(5, 2, 4)
    assert d.acertar(ruim, itm(8, 2, 4), ruim, nossos={("Velocidade", 0): 5}) == (ruim, [], [("Velocidade", 0, 5, 8)])
    assert d.acertar(ruim, itm(8, 2, 4), ruim, nossos={("Velocidade", 0): 6})[1] == [("Velocidade", 0, 5, 8)]


def test_decidido_igual_ao_componente():
    import equilibrio_de_itens as e
    assert all(e.MUDA[n][0] and {c[0] for c in x} <= {"Acerto"} for n, x in d.DECIDIDOS.items())
