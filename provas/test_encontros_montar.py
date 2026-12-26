import collections
import struct

import encontros as e
import encontros_montar as m
import pytest
from test_encontros import IDS, area

TAB = b"2DA V1.0\r\n0\r\n           RDGnoll    RDKobold\r\nDifficulty 20         15\r\n1          gnoll      kobold\r\n2          *          kobold\r\n"


def cre(poder, xp=35, nivel=5, magias=0, roteiro=b"", raca=7):
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<II", d, 0x14, xp, poder)
    d[0x234] = nivel
    d[0x280:0x284], d[0x272], d[0x268:0x268 + len(roteiro)] = b"MORT", raca, roteiro
    struct.pack_into("<II", d, 0x2A8, len(d), 3)
    for circulo in range(3):
        d += struct.pack("<4HII", circulo, 2, 2, 1, 0, magias)
    return bytes(d)


class Leitor:
    def __init__(self, arq):
        self.arq = arq

    def nomes(self, ext):
        return {n for n, x in self.arq if x == ext}

    def ler(self, n, ext):
        return IDS.get(n) if ext == "ids" else self.arq.get((n, ext), b"")


@pytest.fixture
def arq():
    a = {("spawngrp", "2da"): TAB}
    for b in m.BANDOS.values():
        a |= {(c, "cre"): cre(4) for c in b.split() if not c.startswith("uvenc")}
    return a | {(x[0], "cre"): cre(6, 2000, 6, 1, b"LUTA") for x in m.FICHAS.values()} | {(x[1], "cre"): cre(6, raca=1) for x in m.FICHAS.values() if x[1]} | {("unico", "cre"): cre(4), ("ankheg", "cre"): cre(25)}


def livre(*pontos):
    d = bytearray(area(pontos))
    struct.pack_into("<H", d, 0x48, 1)
    return bytes(d)


def test_ponto_vira_bandos_e_o_resto_fica(arq):
    d = livre(((b"GIBBER", b"WOLF"), 1, 2, 1), ((b"RDKOBOLD",), 2, 1, 1), ((b"UNICO", b"WOLF"), 1, 1, 1), ((b"ANKHEG",), 1, 1, 1), ((b"WOLF",), 1, 1, 0))
    fonte = m.Fonte(Leitor(arq))
    novo, feitos = m.area(fonte, d)
    assert [f[2][0][:2] for f in feitos] == [["uvgibber", "uvlobo"], ["ankheg"]] and feitos[1][2][2:] == (534, 4)
    ps = list(e.pontos(novo))
    assert ps[0][1][:2] == ["uvgibber", "uvlobo"] and set(ps[0][1][2:]) == {"uvbandid", "uvhobgob", "uvkobold", "uvxvart"}
    assert ps[1:3] == list(e.pontos(d))[1:3] and ps[4] == list(e.pontos(d))[4]
    z = 0x11C
    assert novo[z + 0x98:z + 0xA2] == bytes([30, 30, 10, 10, 10, 10, 0, 0, 0, 0]) and struct.unpack_from("<H", novo, z + 0x7A)[0] == 0xA0
    assert m.area(fonte, novo)[1] == [] or all(x[0] != ps[0][0] for x in m.area(m.Fonte(Leitor(arq | {("spawngrp", "2da"): m.tabela(fonte)})), novo)[1])


def test_masmorra_nao_ganha_vizinho(arq):
    d = area([((b"KOBOLD",), 1, 2, 1), ((b"SKELETS",), 1, 2, 1)])
    assert [f[2][0] for f in m.area(m.Fonte(Leitor(arq)), d)[1]] == [["uvkobold"], ["uvesquel"]]


def test_um_bando_por_vez_mesmo_com_ursos(arq):
    n = m.mudar(m.Fonte(Leitor(arq)), ["bearbl", "wolf"], 1, 1, 0, collections.Counter())
    assert n[3] == len(m.BANDOS["UVURSO"].split()) == 5


def test_verba_para_o_bando_no_meio(arq):
    """A conta começa no Difficulty (1) e quem a faz chegar à verba ainda nasce: seis bandidos no nível 1, a maga fica para depois."""
    arq |= {("bandit", "cre"): cre(6)}
    f = m.Fonte(Leitor(arq))
    assert [f.sai("uvbandid", 534, 8, s)[0] for s in (1, 6, 18)] == [1, 6, 8] and m.BANDOS["UVBANDID"].split().index("uvencbm") == 6


def test_ficha_luta_e_tem_corpo_de_gente(arq):
    """26/12: as primeiras fichas eram cópias de quem não tem roteiro: a maga ficaria parada."""
    d = m.Fonte(Leitor(arq)).novas["uvencbm"]
    assert (d[0x234], struct.unpack_from("<II", d, 0x14), d[0x280], d[0x272], e.s8(d[0x268:])) == (3, (120, 6), 0, 1, "luta")
    assert [struct.unpack_from("<I", d, 0x2D4 + 16 * i + 12)[0] for i in range(3)] == [1, 1, 0]
    with pytest.raises(SystemExit):
        m.ficha(cre(6), None, 3, 11, 120, 6)


def test_tabela_guarda_as_colunas_antigas(arq):
    f = m.Fonte(Leitor(arq))
    novo = Leitor(arq | {("spawngrp", "2da"): m.tabela(f)} | {(n, "cre"): d for n, d in f.novas.items()})
    g = e.grupos(novo)
    assert {k: g[k] for k in ("rdgnoll", "rdkobold")} == e.grupos(Leitor(arq))
    assert g["uvbandid"] == (1, m.BANDOS["UVBANDID"].split()) and len(g["uvurso"][1]) == 5
    with pytest.raises(SystemExit):
        m.tabela(m.Fonte(novo))


def desc(nomes, dif, mx, modo=0, tipo=1):
    d = bytearray(area(descanso=(nomes, mx, 8, 8)))
    z, = struct.unpack_from("<I", d, 0xC0)
    struct.pack_into("<H", d, 0x48, tipo)
    struct.pack_into("<H", d, z + 0x9A, dif)
    struct.pack_into("<H", d, z + 0xAC, modo)
    return bytes(d)


def test_descanso_de_estrada_usa_os_bandos_e_o_do_icewind_mistura_a_lista(arq):
    arq |= {("rorog", "cre"): cre(6, 400), ("rxama", "cre"): cre(5, 700), ("rgig", "cre"): cre(9, 9000)}
    f = m.Fonte(Leitor(arq))
    novo, feitos = m.area(f, desc((b"GIBBER",), 2, 10))
    assert feitos[0][0] == m.DESCANSO and e.descanso(novo)[:3] == (["uvgibber", "uvbandid", "uvhobgob", "uvkobold", "uvxvart"], 5, 8)
    novo, _ = m.area(f, desc((b"ROROG", b"RXAMA"), 21, 3, tipo=0))
    z = 0x11C
    assert e.descanso(novo)[:3] == (["rxama", "rorog"], 21, 5) and struct.unpack_from("<H", novo, z + 0xAC)[0] == 0x60 and novo[z + 0xAE:z + 0xB0] == bytes([10, 10])
    assert m.area(f, novo)[1] == [] and m.area(f, desc((b"RGIG",), 21, 3))[1] == [] and m.area(f, desc((b"RDKOBOLD",), 2, 1))[1] == []


def test_verba_do_descanso_nao_divide_por_cem(arq):
    f = m.Fonte(Leitor(arq | {("bandit", "cre"): cre(6)}))
    assert (f.sai("gibber", 2, 10, 6, True)[0], f.sai("uvbandid", 5, 8, 6, True)[0], f.sai("uvbandid", 5, 8, 18, True)[0]) == (3, 5, 8)
