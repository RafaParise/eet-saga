import struct

import cargas_do_norte as C


def item(nome, *cargas):
    return nome.encode().ljust(8, b"\0") + struct.pack("<H3HI", 0, *cargas, 1)


def test_na_mochila_le_a_carga_de_cada_copia_e_ignora_a_variavel_de_mesmo_nome():
    itens = item("UVJ389", 2, 0, 0) + item("uvj3891", 7, 0, 0) + item("uvj389", 1, 0, 0)
    ficha = bytearray(0x2D4) + itens
    struct.pack_into("<II", ficha, 0x2BC, 0x2D4, 3)
    gam = bytearray(0x40 + 352)
    struct.pack_into("<II", gam, 0x20, 0x40, 1)
    struct.pack_into("<II", gam, 0x44, len(gam), len(ficha))
    assert C.na_mochila(bytes(gam + ficha + b"UVJ389".ljust(84, b"\0")), "uvj389") == [(2, 0, 0), (1, 0, 0)]


def test_quantidade_sai_do_roteiro():
    assert C.cargas_do_tph('AddStoreItem("ribald","uvj044",3,1)\nAddStoreItem("taerum","uvj001",1,1)') == {("ribald", "uvj044"): 3, ("taerum", "uvj001"): 1}
