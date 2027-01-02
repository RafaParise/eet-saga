import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dano_que_sobra as d  # noqa: E402


def ficha(vida, *efeitos, v2=1):
    b = bytearray(0x2D4)
    b[0x33] = v2
    struct.pack_into("<h", b, 0x24, vida)
    struct.pack_into("<II", b, 0x2C4, 0x2D4, len(efeitos))
    for op, quanto, tipo, ate in efeitos:
        e = bytearray(264)
        struct.pack_into("<I8xiI", e, 8, op, quanto, tipo)
        struct.pack_into("<I", e, 0x20, ate)
        b += e
    return bytes(b)


def test_so_o_veneno_por_vencer_conta():
    f = ficha(100, (25, 3, 3, 130 * 15), (25, 3, 3, 90 * 15), (12, 3, 3, 130 * 15))
    assert d.venenos(f, 100) == [(3, 3, 30.0)] and d.resto(f, 100) == 10
    assert d.resto(ficha(100, (25, 2, 2, 110 * 15)), 100) == 20 and d.resto(ficha(100, (25, 9, 0, 110 * 15)), 100) == 10
    assert d.resto(ficha(100, (25, 0, 3, 110 * 15), (25, 5, 1, 110 * 15)), 100) == 0
    assert d.venenos(ficha(100, (25, 3, 3, 130 * 15), v2=0), 100) == []


def test_o_resto_de_uma_fase_aparece_na_seguinte():
    """a partida do bardo: o 3o perdeu 10 sem levar flecha; o 1o perdeu 50 e nada vinha de antes; quem nao perdeu nao sai"""
    a = (100, {"uvqi1": ficha(300), "uvqi2": ficha(300), "uvqi3": ficha(200, (25, 3, 3, 130 * 15))})
    b = (157, {"uvqi1": ficha(250), "uvqi2": ficha(300), "uvqi3": ficha(190)})
    assert d.comparar([a, b]) == [(1, "uvqi1", 50, 0), (1, "uvqi3", 10, 10)]
    assert d.comparar([b]) == []
