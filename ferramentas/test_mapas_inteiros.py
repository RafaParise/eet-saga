"""O leitor de mapas acha ladrilho e pagina que faltam"""
import struct

import mapas_inteiros as m


def are(wed):
    return b"AREAV1.0" + wed.ljust(8, b"\0")


def wed(tis, ladrilho):
    return b"WED V1.3" + struct.pack("<6I", 1, 0, 32, 0, 0, 0) + struct.pack("<HH8sIII", 1, 1, tis.ljust(8, b"\0"), 0, 56, 66) + struct.pack("<HHhI", 0, 1, -1, 0) + struct.pack("<H", ladrilho)


def tis(*paginas):
    return b"TIS V1  " + struct.pack("<4I", len(paginas), 12, 24, 64) + b"".join(struct.pack("<iii", p, 0, 0) for p in paginas)


def jogo(tmp_path, ladrilho=1, paginas=(0, 1), pvrz=("x000100", "x000101")):
    o = tmp_path / "override"
    o.mkdir()
    (tmp_path / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<4I", 0, 0, 24, 24))
    (o / "xx0001.are").write_bytes(are(b"XX0001"))
    (o / "xx0001.wed").write_bytes(wed(b"XX0001", ladrilho))
    (o / "xx0001.tis").write_bytes(tis(*paginas))
    for p in pvrz:
        (o / f"{p}.pvrz").write_bytes(b"")
    return m.conferir(m.Mapas(tmp_path))[0]


def test_inteiro(tmp_path):
    assert not jogo(tmp_path)


def test_ladrilho_que_falta(tmp_path):
    assert "pede o 2" in jogo(tmp_path, ladrilho=2)["xx0001"][0]


def test_pagina_que_falta(tmp_path):
    assert "faltam as paginas [1]" in jogo(tmp_path, pvrz=("x000100",))["xx0001"][0]
