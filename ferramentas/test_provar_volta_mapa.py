"""provar_volta_mapa: o mapa so com Nashkel e o julgamento pelos controles"""
import struct

import pytest

import provar_volta_mapa as p


def mundo(nomes):
    d = bytearray(16 + 0xB8 + 0xF0 * len(nomes))
    struct.pack_into("<II", d, 8, 1, 16)
    struct.pack_into("<II", d, 16 + 0x20, len(nomes), 16 + 0xB8)
    for i, n in enumerate(nomes):
        o = 16 + 0xB8 + 0xF0 * i
        d[o:o + len(n)] = n.encode()
        struct.pack_into("<I", d, o + 0x30, 7)
    return bytes(d)


def test_so_nashkel_fica_no_mapa():
    d = p.so_nashkel(mundo(["AR0020", "BG4800", "AR0700"]), 13)
    assert [struct.unpack_from("<I", d, 16 + 0xB8 + 0xF0 * i + 0x30)[0] for i in range(3)] == [15, 13, 0]
    with pytest.raises(ValueError):
        p.so_nashkel(mundo(["AR0020", "AR0700"]), 13)


@pytest.mark.parametrize("viajou, saida", [({15: True, 0: False, 13: True}, 0), ({15: True, 0: False, 13: False}, 0), ({15: False, 0: False, 13: False}, 1),
                                           ({15: True, 0: True, 13: True}, 1), ({15: True, 0: None, 13: True}, 2), ({15: True, 13: True}, 2)])
def test_julgar(viajou, saida):
    assert p.julgar(viajou)[0] == saida


def test_resposta_muda_com_o_caso_do_meio():
    assert p.julgar({15: True, 0: False, 13: True})[1].endswith(": VOLTA") and "NAO volta" in p.julgar({15: True, 0: False, 13: False})[1]


def test_nao_saiu_vale_sem_o_save():
    ida = "INFO: LUA: UVREF MAPA aberto\nINFO: LUA: UVREF DESTINO 458 em 1042,4\n"
    assert p.foi(ida, "BG4800") is True
    assert p.foi(ida, "AR0020") is False
    assert p.foi(ida, None) is None  # caiu no meio: nao diz nada
    assert p.foi(ida + "INFO: LUA: UVREF NAO SAIU\n", None) is False
    assert p.foi("", "AR0020") is None  # o mapa nem abriu
