import struct

import comparar_subracas as c


def magia(*efs):
    d = bytearray(0x72)
    struct.pack_into("<I", d, 0x6A, 0x72)
    for op, p1, p2 in efs:
        e = bytearray(48)
        struct.pack_into("<Hxxii", e, 0, op, p1, p2)
        d += e
    return bytes(d)


def test_tabela_ignora_cabecalho_e_le_negativo():
    assert c.tabela("2DA V1.0\n0\n  MOD_STR MOD_DEX MOD_CON MOD_INT MOD_WIS MOD_CHR\nELF 0 1 -1 0 0 0\n") == {"ELF": [0, 1, -1, 0, 0, 0]}


def test_magia_soma_os_dois_menos_um_e_ignora_o_resto():
    assert c.da_magia(magia((6, -1, 0), (318, 3, 133), (6, -1, 0), (166, 50, 0), (15, 18, 1))) == [0, 0, 0, 0, 0, -2]


def test_drow_na_metade_e_dourado_com_destreza_a_menos():
    assert c.comparar([0, 1, -1, 0, 0, 0], [0, 0, 0, 1, 0, 1], [0, 2, -2, 2, 0, 2])[2] == []
    assert c.comparar([0, -1, 1, 0, 0, -1], [0, -1, 0, 0, 0, 1], [0, -2, 2, 0, 0, 0])[2] == ["Des -2, seria -1"]
