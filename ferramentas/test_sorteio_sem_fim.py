import struct

import sorteio_sem_fim as s

P = {"fraco": 1, "forte": 50, "rdkobold": None}.get


def test_primeira_sem_peso_congela():
    assert s.congela("x ponto 0", 2, 0x60, ["fraco", "forte"], [0, 5], P) == ["forte"]
    assert s.congela("x ponto 0", 2, 0x60, ["fraco", "forte"], [0, 0], P) == ["forte"]  # tudo zero: sai sempre a ultima


def test_o_que_nao_congela():
    assert not s.congela("x ponto 0", 2, 0x60, ["fraco", "forte"], [1, 5], P)
    assert not s.congela("x ponto 0", 2, 0x40, ["fraco", "forte"], [0, 5], P)  # sem pesos o sorteio e por igual
    assert not s.congela("x ponto 0", 2, 0x20, ["fraco", "forte"], [0, 5], P)  # sem sortear de novo, repete a primeira
    assert not s.congela("x ponto 0", 50, 0x60, ["fraco", "forte"], [0, 5], P)  # cabe na menor verba


def test_grupo_no_descanso_nasce_sempre_e_no_ponto_nao():
    assert not s.congela("x descanso", 2, 0x60, ["fraco", "rdkobold"], [0, 5], P)
    assert s.congela("x ponto 0", 2, 0x60, ["fraco", "rdkobold"], [0, 5], P) == ["rdkobold"]


def test_le_ponto_e_descanso():
    d = bytearray(0x100 + 200 + 0xE4)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<II", d, 0x60, 0x100, 1)
    struct.pack_into("<I", d, 0xC0, 0x1C8)
    d[0x100 + 0x24:0x100 + 0x29] = b"FRACO"
    d[0x100 + 0x2C:0x100 + 0x31] = b"FORTE"
    struct.pack_into("<HHHH", d, 0x100 + 0x74, 2, 300, 6, 0x60)
    d[0x100 + 0x98:0x100 + 0x9A] = bytes([0, 9])
    d[0x1C8 + 0x48:0x1C8 + 0x4D] = b"FRACO"
    struct.pack_into("<HH", d, 0x1C8 + 0x98, 1, 2)
    struct.pack_into("<H", d, 0x1C8 + 0xA6, 1)
    assert list(s.sorteios("x", bytes(d))) == [("x ponto 0", 3, 0x60, ["fraco", "forte"], [0, 9]), ("x descanso", 2, 0, ["fraco"], [0])]
