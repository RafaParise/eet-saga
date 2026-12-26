import struct

import mapas_inteiros as m


def wed(tis, ladrilhos, sec=0xFFFF):
    """uma camada de 1 linha; cada celula pede um ladrilho"""
    n = len(ladrilhos)
    ot, oi = 32 + 24, 32 + 24 + 10 * n
    cab = b"WED V1.3" + struct.pack("<IIIIII", 1, 0, 32, 0, 0, 0)
    cam = struct.pack("<HH8sIII", n, 1, tis.encode(), 0, ot, oi)
    return cab + cam + b"".join(struct.pack("<HHHI", i, 1, sec, 0) for i in range(n)) + struct.pack(f"<{n}H", *ladrilhos)


def jogo(**a):
    arqs = {k.replace("_", "."): v for k, v in a.items()}
    return (lambda n, e: arqs.get(f"{n}.{e}", b"")), (lambda n, e: f"{n}.{e}" in arqs)


ARE = b"AREAV1.0" + b"AR1100".ljust(8, b"\0") + bytes(300)
PVR = b"".join(struct.pack("<III", p, 0, 0) for p in (0, 0, 1))
CAB = b"TIS V1  " + struct.pack("<IIII", 3, 12, 24, 64)


def test_inteiro():
    assert m.problemas("ar1100", *jogo(ar1100_are=ARE, ar1100_wed=wed("AR1100", [0, 1, 2]), ar1100_tis=CAB + PVR, a110000_pvrz=b"x", a110001_pvrz=b"x")) == []


def test_ladrilho_alem_do_fim_e_pagina_que_falta():
    r = m.problemas("ar1100", *jogo(ar1100_are=ARE, ar1100_wed=wed("AR1100", [0, 3]), ar1100_tis=CAB + PVR, a110000_pvrz=b"x"))
    assert "ladrilho 3 de ar1100.tis, que so tem 3" in r[0] and "a110001" in r[1] and len(r) == 2


def test_o_secundario_tambem_conta():
    assert "ladrilho 9" in m.problemas("ar1100", *jogo(ar1100_are=ARE, ar1100_wed=wed("AR1100", [0], sec=9), ar1100_tis=CAB + PVR, a110000_pvrz=b"x", a110001_pvrz=b"x"))[0]


def test_sem_wed_e_sem_tis():
    assert m.problemas("ar1100", *jogo(ar1100_are=ARE)) == ["sem ar1100.wed"]
    assert "que nao existe" in m.problemas("ar1100", *jogo(ar1100_are=ARE, ar1100_wed=wed("AR1100", [0])))[0]


def test_tis_de_paleta_do_bif():
    assert m.ladrilhos(bytes(5120 * 4)) == (4, None) and m.ladrilhos(PVR) == (3, {0, 1})
