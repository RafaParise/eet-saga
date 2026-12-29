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


def test_o_desvio_do_legado_de_bhaal_e_aceito_e_a_sombra_tambem_e_julgada():
    nuvem = [(318, 0, 0, 0), (13, 4, 0, 0), (13, 6, 5, 4), (12, 1, 10, 0)]
    sombra = [(318, 0, 0, 0), (13, 16, 0, 0), (13, 18, 17, 4), (12, 1, 10, 0)]
    b = bytearray(feitico((326, 0, 0, 0), (324, 0, 0, 0), *nuvem))
    assert fc.desvio(bytes(b)) == ""  # sem os nomes no lugar nao e o desvio do 1250
    b[0x9A + 0x14:0x9A + 0x1A], b[0x9A + 48 + 0x14:0x9A + 48 + 0x1B] = b"UVD021", b"IWIN991"
    assert fc.desvio(bytes(b)) == "uvd021" and fc.desvio(feitico(*nuvem)) == ""
    mudo = bytearray(b)
    mudo[0x9A + 48:0x9A + 50] = struct.pack("<H", 318)  # o 2250 troca o 324 do feitico sem nome
    assert fc.desvio(bytes(mudo)) == "uvd021"
    efs = fc.efeitos(bytes(b), "spl")
    assert fc.julgar("iwin991", "spl", efs, sombra) == []
    assert len(fc.julgar("iwin991", "spl", efs, nuvem)) == 1 and len(fc.julgar("iwin991", "spl", efs, [])) == 1  # sombra sem os 12 niveis, ou que nao existe
    assert len(fc.julgar("iwin991", "spl", efs)) == 1  # dois efeitos a mais que nao sao o desvio
