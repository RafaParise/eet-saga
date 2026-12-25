"""mapa.py com mapas falsos: nada do jogo comprado entra aqui."""
import struct

import pytest

import mapa


def wmp(tamanho, bam, areas, ligacoes=b""):
    """areas = [(nome, marca, icone, x, y, texto)]"""
    c = bytearray(0x10 + 0xB8)
    struct.pack_into("<8sII", c, 0, b"WMAPV1.0", 1, 0x10)
    ao = len(c)
    lo = ao + mapa.AREA * len(areas)
    struct.pack_into("<8sII", c, 0x10, b"WORLDMAP", *tamanho)
    struct.pack_into("<IIII8s", c, 0x10 + 0x20, len(areas), ao, lo, len(ligacoes) // mapa.LIGACAO, bam)
    for n, marca, icone, x, y, texto in areas:
        a = bytearray(mapa.AREA)
        a[:8] = n.encode().ljust(8, b"\0")
        struct.pack_into("<5I", a, 0x30, marca, icone, x, y, texto)
        c += a
    return bytes(c) + ligacoes


ANTIGO = wmp((100, 50), b"MAPICONS", [("AR1", 3, 1, 10, 20, 700), ("AR2700", 4, 2, 5, 6, 701)], b"L" * mapa.LIGACAO)
NOVO = wmp((8500, 6300), b"BPBGTMAP", [("AR9", 0, 0, 1, 1, 9), ("AR1", 7, 5, 1000, 2000, 1)])


def test_so_o_desenho_e_a_posicao_vem_do_novo():
    d = mapa.juntar(ANTIGO, NOVO)
    a = mapa.areas(d)
    assert list(a) == ["AR1", "AR2700"]
    assert struct.unpack_from("<5I", d, a["AR1"] + 0x30) == (3, 5, 1000, 2000, 700)
    assert struct.unpack_from("<5I", d, a["AR2700"] + 0x30) == (4, 2, 1800, 4060, 701)
    assert struct.unpack_from("<II", d, 0x18) == (8500, 6300) and b"BPBGTMAP" in d
    assert mapa.defeitos(ANTIGO, d) == []
    assert mapa.juntar(ANTIGO, d) == d  # repetir nao muda


def test_area_sem_lugar_para_tudo():
    with pytest.raises(ValueError):
        mapa.juntar(ANTIGO, NOVO, sem_lugar={})


def test_defeito_aparece():
    assert mapa.defeitos(ANTIGO, NOVO)
    d = bytearray(mapa.juntar(ANTIGO, NOVO))
    struct.pack_into("<I", d, mapa.areas(d)["AR1"] + 0x40, 5)  # nome trocado
    d[-1] ^= 1  # ligacao trocada
    assert len(mapa.defeitos(ANTIGO, bytes(d))) == 2
