import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_protagonista as m  # noqa: E402

FINAL = Path.home() / "Jogos/EET-iwd/eet"


def test_lugares():
    busca = [[1] * 80 for _ in range(12)] + [[0] * 80] + [[1] * 80 for _ in range(6)]  # um corredor e, atras da parede, um canto fechado
    eu = (20 * 16, 6 * 12)
    longe, perto = m.lugares(busca, eu, "bg1")
    assert m.pl.dist(perto, eu) < 160 < 300 < m.pl.dist(longe, eu) and longe[1] < 144 and perto[1] < 144
    assert m.lugares(busca, eu, "semcaminho")[0][1] > 156
    assert m.lugares([[1] * 80 for _ in range(12)], eu, "semcaminho") is None


def test_comeca_em():
    ficha = bytearray(0x2D4 + 264)
    ficha[0x33] = 1
    struct.pack_into("<II", ficha, 0x2C4, 0x2D4, 1)
    ficha[0x2D4:] = b"velho".ljust(264, b"\0")
    g = bytearray(0x80 + 704)
    struct.pack_into("<II", g, 0x20, 0x80, 2)
    for i in (0, 1):
        struct.pack_into("<HII", g, 0x80 + 352 * i + 2, i, len(g), len(ficha))
        g += ficha
    onde = {0: (2872, 1350), 1: (3176, 1278)}
    b = m.comeca_em(bytes(g), "BG0123", onde)
    assert b[0x40:0x46] == b[0x58:0x5E] == b"BG0123" and len(b) == len(g)
    for i, z in enumerate((0x80, 0x80 + 352)):
        assert b[z + 0x18:z + 0x1E] == b"BG0123" and struct.unpack_from("<HH", b, z + 0x20) == onde[i]
    com = m.equipe(m.comeca_em(bytes(g), "BG0123", onde, 39))
    assert com[1] == bytes(ficha)
    o, n = struct.unpack_from("<II", com[0], 0x2C4)
    assert n == 2 and com[0][o:o + 5] == b"velho" and struct.unpack_from("<I", com[0], o + 264 + 8)[0] == 39 and len(com[0]) == o + 528


def test_quem():
    g = bytearray(0x40 + 704)
    struct.pack_into("<II", g, 0x20, 0x40, 2)
    for i, t in enumerate((b"nada", b"uvmarca")):
        struct.pack_into("<HII", g, 0x40 + 352 * i + 2, i, len(g), len(t))
        g += t
    assert m.quem(bytes(g)) == "outro" and m.quem(bytes(g).replace(b"uvmarca", b"uvmuuuu")) == "ninguem"
    assert m.julgar("dormindo", "outro") and not m.julgar("bg1", "outro") and m.julgar("semcaminho", "protagonista") and not m.julgar("semcaminho", "ninguem")


@pytest.mark.skipif(not (FINAL / "chitin.key").exists(), reason="precisa do jogo")
def test_no_jogo():
    l = m.Leitor(FINAL)
    for c, (area, ficha, _q) in m.CASOS.items():
        d = l.ler(area.lower(), "are")
        assert m.nome_de_roteiro(d, ficha, l.ler(ficha.lower(), "cre")).upper() == {"iwd1": "BROGAN", "iwd2": "MARCHONOFWDEEP"}.get(c, ficha)
        assert m.lugares(m.pl.ler_busca(l.ler(area.lower() + "sr", "bmp")), m.pessoa_da_area(d, ficha), c, m.pl.ler_area(d)["caixas"]), c
