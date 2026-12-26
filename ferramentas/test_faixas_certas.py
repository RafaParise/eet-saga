"""Efeito com maximo menor que o minimo e acusado, dado de dano nao; a Lanca e a nuvem tem de estar como o texto e o IWD2 original mandam. Sem jogo."""
import struct

import faixas_certas as fc


def feitico(*efs):
    """um .spl com uma habilidade e os efeitos (opcode, maximo, minimo, salvamento)"""
    b = bytearray(0x72 + 0x28 + 48 * len(efs))
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x9A, 0, 0)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efs), 0)
    for k, (op, mx, mn, sv) in enumerate(efs):
        struct.pack_into("<H", b, 0x9A + 48 * k, op)
        struct.pack_into("<iiI", b, 0x9A + 48 * k + 0x1C, mx, mn, sv)
    return bytes(b)


def ve(nome, *efs):
    return fc.julgar(nome, "spl", fc.efeitos(feitico(*efs), "spl"))


def test_so_acusa_faixa_que_ninguem_alcanca():
    assert ve("x", (12, 3, 6, 0), (13, 9, 6, 0), (13, 0, 6, 0), (13, 6, 6, 0), (0, 0, 0, 0)) == []
    assert ve("x", (12, 3, 6, 0), (321, 3, 6, 0)) == ["x.spl: o efeito 321 nunca age (nivel maximo 3, minimo 6)"]


def test_o_brilho_da_lanca_nao_pede_salvamento():
    assert ve("iwpr216", (12, 3, 6, 1), (8, 0, 0, 0), (0, 0, 0, 0), (174, 0, 0, 1)) == []
    assert len(ve("iwpr216", (12, 3, 6, 1), (8, 0, 0, 1), (0, 0, 0, 1))) == 2 and ve("outro", (0, 0, 0, 1)) == []


def test_a_nuvem_do_golem():
    assert ve("iwin991", (318, 0, 0, 0), (13, 4, 0, 0), (13, 6, 5, 4), (12, 1, 10, 0)) == []
    assert len(ve("iwin991", (318, 5, 0, 0), (13, 9, 6, 0), (13, 2, 6, 4), (12, 1, 8, 0))) == 2
