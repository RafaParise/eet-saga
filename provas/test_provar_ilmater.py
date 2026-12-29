"""o Ilmater: o que reprova em vestir, no voto e no raio"""
import struct

import provar_ilmater as m
from test_provar_terreno import ficha

I = {m.NA_MAO: m.BASTAO}
NA_MOCHILA = {**I, 21: m.PLACAS, 22: m.ESCUDO, 23: m.ELMO}
SO_ELMO = {**I, 21: m.PLACAS, 22: m.ESCUDO, m.NO_ELMO: m.ELMO}
TUDO = {**I, m.NO_CORPO: m.PLACAS, m.NO_BRACO: m.ESCUDO, m.NO_ELMO: m.ELMO}


def com_vida(perda, *efs):
    b = bytearray(ficha([(op, 0, "UVIM081") for op in efs]))
    struct.pack_into("<h", b, 0x24, 300 - perda)
    return bytes(b)


def test_veste():
    assert m.julgar_veste("controle", [NA_MOCHILA, TUDO], 4)[:2] == ([], [])
    assert len(m.julgar_veste("controle", [NA_MOCHILA, NA_MOCHILA], 0)[1]) == 4  # nada aconteceu: sem prova, e nao certo
    assert m.julgar_veste("ilmater", [NA_MOCHILA, SO_ELMO], 0)[:2] == ([], [])
    assert len(m.julgar_veste("ilmater", [NA_MOCHILA, TUDO], 4)[0]) == 3
    assert m.julgar_veste("ilmater", [NA_MOCHILA, NA_MOCHILA], 0)[1]  # o mouse nao funcionou
    assert m.julgar_veste("vestido", [TUDO, SO_ELMO], 0)[:2] == ([], []) and "PLAT01" in m.julgar_veste("vestido", [TUDO, SO_ELMO], 0)[2]
    assert m.julgar_veste("ilmater", [NA_MOCHILA, I], 0)[0]  # item sumiu


def test_cliques_largam_onde_deve():
    x = m.cliques(False).split()
    assert x.index("clique:INVENTORY/group0") < x.index("clique:INVENTORY/armor") < x.index("clique:INVENTORY/shield") < x.index("clique:INVENTORY/helmet")
    assert "INVENTORY/group4" in m.cliques(True)


def voto(nivel, extra=()):
    b = bytearray(ficha([(181, 2, "UVIM07A"), (181, 12, "UVIM07A"), (144, 0, "UVIM07A"), *extra]))
    o, = struct.unpack_from("<I", b, 0x2C4)
    struct.pack_into("<i", b, o + 2 * 264 + 0x18, 6)
    return bytes(b)


def test_voto():
    assert m.julgar_voto(9, 1, voto(9), "UVIM07") == []
    assert len(m.julgar_voto(9, 10, voto(9, [(0, 1, "UVIM07B")]), "UVIM07")) == 2
    assert len(m.julgar_voto(9, 1, ficha(), "UVIM07")) == 4


def test_raio():
    j = lambda quem, *s: m.julgar_raio(9, quem, 300, list(s), "UVIM08")[0]  # noqa: E731
    fim = com_vida(27)
    assert j("falha", com_vida(9, 45), com_vida(18, 45), fim) == []
    assert j("meio", com_vida(9, 45), com_vida(13, 176, 189, 278), com_vida(13)) == []
    assert j("passa", com_vida(4, 176, 189, 278), com_vida(4)) == []
    assert j("falha", com_vida(12, 45, 278), fim)  # as duas coisas juntas
    assert j("falha", com_vida(9, 45), com_vida(9))  # as rolagens seguintes nao vieram
    assert j("passa", com_vida(4, 176, 189, 278), com_vida(13))  # passou e continuou
    assert j("golem", com_vida(3), com_vida(3)) and j("golem", com_vida(0), com_vida(0)) == []
    assert m.julgar_raio(9, "falha", 300, [fim, None], "UVIM08")[1]
