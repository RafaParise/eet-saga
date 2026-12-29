"""a prova do menu duplo: que botao apertar, e o que reprova"""
import struct

import pytest

import provar_menu_duplo as m


def ficha(natos=(), efs=()):
    """CRE de mentira: poderes natos conhecidos e efeitos (op, recurso)"""
    b = bytearray(0x2D4)
    struct.pack_into("<6I", b, 0x2A0, len(b), len(natos), 0, 0, 0, 0)
    for n in natos:
        b += n.encode().ljust(8, b"\0") + struct.pack("<HH", 0, 2)
    struct.pack_into("<II", b, 0x2C4, len(b), len(efs))
    for op, r in efs:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        e[0x28:0x30] = r.encode().ljust(8, b"\0")
        b += e
    return bytes(b)


def test_apertos_com_e_sem_setas():
    assert [m.apertos(k, n) for k, n in ((0, 12), (11, 12), (0, 13), (9, 16))] == [[0], [11], [1], [10]]
    assert m.apertos(17, 18) == [11, 10]  # medido em partida: a seta para nas 10 ultimas
    assert m.apertos(14, 34) == [11, 5] and m.apertos(33, 34) == [11, 11, 11, 10]
    for k, n in ((16, 16), (4, 4), (-1, 4)):
        with pytest.raises(ValueError):
            m.apertos(k, n)


MYSTRA = [(172, 0, "UVPM04"), (206, 0, "SPWI125")]
BARDO = [(171, 0, "UVBA05W"), (172, 0, "UVBA05")]


def test_escolha_certa_passa():
    assert m.julgar("UVPM04", MYSTRA, ficha(efs=[(206, "SPWI125")])) == []
    assert m.julgar("UVBA05", BARDO, ficha(natos=["UVBA05W"])) == []


def test_reprova_o_que_falta_ou_sobra():
    assert len(m.julgar("UVPM04", MYSTRA, ficha(natos=["UVPM04"]))) == 2  # o segundo menu nao abriu
    assert len(m.julgar("UVPM04", MYSTRA, ficha(efs=[(206, "SPWI122")]))) == 1  # abriu, e deu outro feitico
    assert len(m.julgar("UVBA05", BARDO, ficha())) == 1
    assert len(m.julgar("UVPM04", [(172, 0, "UVPM04")], ficha())) == 1  # escolha vazia


def test_roteiro_aperta_na_ordem():
    f, n = m.fases(lambda x: x, [("UVPM04", [2, 3])])
    assert [x[1] for x in f if "OnLButton" in x[1]] == [f"buttonArray:OnLButtonPressed({b})" for b in (11, 0, 2, 3)] and n == 4
