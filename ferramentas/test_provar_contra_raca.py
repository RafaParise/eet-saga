import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_contra_raca as m  # noqa: E402

QUEM = [f"p{i}" for i in range(6)]


def item():
    """um golpe com 1 efeito, depois de 1 efeito de vestir"""
    b = bytearray(0x72 + 0x38 + 2 * 0x30)
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x72 + 0x38, 0, 1)
    struct.pack_into("<HH", b, 0x72 + 0x1E, 1, 1)
    struct.pack_into("<H", b, 0x72 + 0x38, 7)
    struct.pack_into("<H", b, 0x72 + 0x38 + 0x30, 9)
    return bytes(b)


def test_marcar():
    b = m.marcar(item(), [(113, m.RACA, 5), (113, m.RACA, 5)])
    oe, ini, q = struct.unpack_from("<IHH", b, 0x6A)
    ops = [struct.unpack_from("<H", b, oe + 0x30 * i)[0] for i in range(4)]
    assert ops == [7, 179, 179, 9] and (ini, q) == (0, 3) and len(b) == len(item()) + 0x60
    assert ops[struct.unpack_from("<H", b, 0x72 + 0x20)[0]] == 9  # o efeito do golpe segue o mesmo
    p = oe + 0x30
    assert struct.unpack_from("<iI", b, p + 4) == (113, 4) and struct.unpack_from("<I", b, p + 0x2C)[0] == 5 and b[p + 0x0C] == 2


def test_julgar():
    cs = m.casos(113, 125)
    bons = [(q, mao, certo) for q, c in zip(QUEM, cs) for mao, certo in zip("DE", c[2]) for _ in range(4)]
    assert m.julgar(bons, cs, QUEM)[1:] == ([], [])
    assert m.julgar([*bons, ("p1", "D", 10)], cs, QUEM)[1] == ["DIFERENTE: controle: outra raca, mao D"]
    assert m.julgar(bons[4:], cs, QUEM)[2]
