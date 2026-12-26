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


def nomes(fonte, lista):
    """os nomes sem o preço: o bicho de quem é a cópia, ou o bando"""
    de = {v: k[0] for k, v in fonte.copias.items()} | {b.lower()[:7] + str(i): b.lower() for b in m.BANDOS for i in range(10)}
    return [de.get(c, c) for c in lista]


def livre(*pontos):
    d = bytearray(area(pontos))
    struct.pack_into("<H", d, 0x48, 1)
    return bytes(d)


def test_ponto_vira_bandos_e_o_resto_fica(arq):
    d = livre(((b"GIBBER", b"WOLF"), 1, 2, 1), ((b"RDKOBOLD",), 2, 1, 1), ((b"UNICO", b"WOLF"), 1, 1, 1), ((b"ANKHEG",), 1, 1, 1), ((b"WOLF",), 1, 1, 0))
    fonte = m.Fonte(Leitor(arq))
    novo, feitos = m.area(fonte, d)
    assert [nomes(fonte, f[2][0][:2]) for f in feitos] == [["rdugibbe", "rdulobo"], ["ankheg"]] and feitos[1][2][2:] == (534, 4)
    ps = list(e.pontos(novo))
    assert nomes(fonte, ps[0][1][:2]) == ["rdugibbe", "rdulobo"] and set(nomes(fonte, ps[0][1][2:])) == {"rdubandi", "rduhobgo", "rdukobol", "rduxvart"}
    assert ps[1:3] == list(e.pontos(d))[1:3] and ps[4] == list(e.pontos(d))[4]
    z = 0x11C
    assert novo[z + 0x98:z + 0xA2] == bytes([30, 30, 10, 10, 10, 10, 0, 0, 0, 0]) and struct.unpack_from("<H", novo, z + 0x7A)[0] == 0xA0
    assert m.area(fonte, novo)[1] == [] or all(x[0] != ps[0][0] for x in m.area(m.Fonte(Leitor(arq | {("spawngrp", "2da"): m.tabela(fonte)})), novo)[1])


def test_masmorra_nao_ganha_vizinho(arq):
    d = area([((b"KOBOLD",), 1, 2, 1), ((b"SKELETS",), 1, 2, 1)])
    fonte = m.Fonte(Leitor(arq))
    assert [nomes(fonte, f[2][0]) for f in m.area(fonte, d)[1]] == [["rdukobol"], ["rduesque"]]


def test_um_bando_por_vez_mesmo_com_ursos(arq):
    n = m.mudar(m.Fonte(Leitor(arq)), ["bearbl", "wolf"], 1, 1, 0, collections.Counter())
    assert n[3] == len(m.BANDOS["RDUURSO"].split()) == 5


def test_verba_para_o_bando_no_meio(arq):
    """A conta começa no Difficulty (1) e quem a faz chegar à verba ainda nasce: seis bandidos no nível 1, a maga fica para depois."""
    arq |= {("bandit", "cre"): cre(6)}
    f = m.Fonte(Leitor(arq))
    assert [f.sai(f.vende("rdubandi", 1.0), 534, 8, s)[0] for s in (1, 6, 18)] == [1, 6, 8] and m.BANDOS["RDUBANDI"].split().index("uvencbm") == 6


def test_ficha_luta_e_tem_corpo_de_gente(arq):
    """26/12: as primeiras fichas eram cópias de quem não tem roteiro: a maga ficaria parada."""
    d = m.Fonte(Leitor(arq)).novas["uvencbm"]
    assert (d[0x234], struct.unpack_from("<II", d, 0x14), d[0x280], d[0x272], e.s8(d[0x268:])) == (3, (20, 6), 0, 1, "luta")
    assert [struct.unpack_from("<I", d, 0x2D4 + 16 * i + 12)[0] for i in range(3)] == [1, 1, 0]
    with pytest.raises(SystemExit):
        m.ficha(cre(6), None, 3, 11, 120, 6)


def test_tabela_guarda_as_colunas_antigas(arq):
    f = m.Fonte(Leitor(arq))
    band, urso = f.vende("rdubandi", 0.3), f.vende("rduurso", 1.0)
    novo = Leitor(arq | {("spawngrp", "2da"): m.tabela(f)} | {(n, "cre"): d for n, d in f.novas.items()})
    g = e.grupos(novo)
    assert {k: g[k] for k in ("rdgnoll", "rdkobold")} == e.grupos(Leitor(arq))
    assert (g[band][0], nomes(f, g[band][1])) == (1, m.BANDOS["RDUBANDI"].split()) and len(g[urso][1]) == 5 and len(band) == 8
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
    assert feitos[0][0] == m.DESCANSO and (nomes(f, e.descanso(novo)[0]), *e.descanso(novo)[1:3]) == (["rdugibbe", "rdubandi", "rduhobgo", "rdukobol", "rduxvart"], 5, 8)
    novo, _ = m.area(f, desc((b"ROROG", b"RXAMA"), 21, 3, tipo=0))
    z = 0x11C
    r = e.descanso(novo)
    assert (nomes(f, r[0]), *r[1:3]) == (["rxama", "rorog"], 21, 5) and struct.unpack_from("<H", novo, z + 0xAC)[0] == 0x60 and novo[z + 0xAE:z + 0xB0] == bytes([10, 10])
    assert m.area(f, novo)[1] == [] and m.area(f, desc((b"RGIG",), 21, 3))[1] == [] and m.area(f, desc((b"RDKOBOLD",), 2, 1))[1] == []


def test_verba_do_descanso_nao_divide_por_cem(arq):
    f = m.Fonte(Leitor(arq | {("bandit", "cre"): cre(6)}))
    assert (f.sai("gibber", 2, 10, 6, True)[0], f.sai(f.vende("rdubandi", 1.0), 5, 8, 6, True)[0], f.sai(f.vende("rdubandi", 1.0), 5, 8, 18, True)[0]) == (3, 5, 8)


def test_a_copia_vale_menos_e_a_original_nao_muda(arq):
    f = m.Fonte(Leitor(arq))
    n = f.barata("ankheg", 0.3)
    assert f.pe(n) == (25, round(35 * 0.3)) and f.pe("ankheg") == (25, 35) and f.barata("ankheg", 0.3) == n and "ankheg" not in f.novas


def test_montar_de_novo_nao_muda_mais_nada(arq):
    arq |= {("bg0001", "are"): livre(((b"GIBBER", b"WOLF"), 1, 2, 1), ((b"ANKHEG",), 1, 1, 1)), ("id0001", "are"): desc((b"ANKHEG", b"UNICO"), 21, 3, tipo=0), ("id0002", "are"): desc((b"ANKHEG",), 21, 3, tipo=0)}
    f, areas = m.calcular(Leitor(arq))
    assert set(areas) == {"bg0001", "id0001", "id0002"}
    novo = arq | {("spawngrp", "2da"): m.tabela(f)} | {(n, "cre"): d for n, d in f.novas.items()} | {(n, "are"): d for n, (d, _) in areas.items()}
    assert m.calcular(Leitor(novo))[1] == {}


def test_a_ficha_que_a_tph_batiza_e_a_que_nasce(arq):
    f = m.Fonte(Leitor(arq))
    assert {"uvencbc", "uvencbm"} <= set(f.inteiros["RDUBANDI"]) & set(f.bandos[f.vende("rdubandi", 0.3).upper()])


def test_nome_de_grupo_que_o_motor_reconhece():
    """26/12: o motor só abre o spawngrp.2da para nome que começa com RD; com UV os pontos ficariam vazios."""
    assert all(b.startswith("RD") and len(b) <= 8 for b in m.BANDOS) and len({b[:7] for b in m.BANDOS}) == 18 and set(m.ESTRADA) | set(m.DE) <= set(m.BANDOS)


def test_a_frase_do_descanso_anda_com_a_criatura(arq):
    def com(d, *falas):
        d = bytearray(d)
        struct.pack_into(f"<{len(falas)}i", d, struct.unpack_from("<I", d, 0xC0)[0] + 0x20, *falas)
        return bytes(d)
    arq |= {("rorog", "cre"): cre(6, 400), ("rxama", "cre"): cre(5, 700), ("bg0001", "are"): com(desc((b"GIBBER", b"WOLF"), 2, 10), 143, 134),
            ("bg0002", "are"): com(desc((b"BANDIT", b"XVART"), 2, 10), 159, 134), ("id0001", "are"): com(desc((b"ROROG", b"RXAMA"), 21, 3, tipo=0), 11, 22)}
    f, areas = m.calcular(Leitor(arq))
    z = 0x11C + 0x20
    assert struct.unpack_from("<2i", areas["id0001"][0], z) == (22, 11)
    d = areas["bg0001"][0]
    assert dict(zip(nomes(f, e.descanso(d)[0]), struct.unpack_from("<6i", d, z))) == {"rdugibbe": 143, "rdulobo": 134, "rdubandi": 159, "rduhobgo": 134, "rdukobol": 134, "rduxvart": 134}


def test_o_preco_e_de_cada_area(arq):
    """26/12: com um preço só, a média ficava igual e a bg2800 dava +75% de experiência."""
    arq |= {(n, "cre"): cre(6, 35, 6, 1, b"LUTA") for n in ("hobsha01", "hobwiz01")}  # no jogo valem 35, não os 2000 do molde
    arq |= {("bg0001", "are"): livre(((b"GIBBER",), 1, 1, 1)), ("bg0002", "are"): livre(((b"GIBBER",), 500, 8, 1))}
    f, areas = m.calcular(Leitor(arq))
    preco = {n: int(x[0][2][0][0][-1]) for n, (_, x) in areas.items()}
    assert preco["bg0001"] < preco["bg0002"]  # onde saía um só, quem nasce agora vale menos
    for n, (_, x) in areas.items():
        a, d = (sum(m.esperado(f, x[0][k], s)[1] for s in (6, 18, 30)) for k in (1, 2))
        assert 0.5 < d / a < 2, (n, a, d)


def test_descanso_ja_mudado_nao_refaz_a_conta(monkeypatch):
    """ID8001 e ID8006 na candidata: 2000 de experiência dá máximo 4; barateada para 1080, a conta refeita pedia 5"""
    import encontros_montar as em

    class F:
        velhos = {}

        def pe(self, c):
            return {"ograo": (12, 2000), "uvx426": (12, 1080)}[c]
    assert em.mudar_descanso(F(), (["ograo"], 6, 1), 1, {})[3] == 4
    assert em.mudar_descanso(F(), (["uvx426"], 6, 4), 1, {}) is None
    assert em.ja_mudada("uvz001") and not em.ja_mudada("uvencbc")


def test_a_maga_tem_adaga_e_as_duas_tem_moedas():
    d = bytearray(0x300)
    struct.pack_into("<II", d, 0x2BC, 0x2D4, 2)
    d[0x2D4:0x2DC], d[0x2E8:0x2F0] = b"BLUN04\0\0", b"RNDTRE03"
    maga, clerigo, morto = (m.equipar(n, bytes(d)) for n in ("uvencbm", "uvencbc", "uvencem"))
    assert maga[0x2D4:0x2DC] == b"DAGG01\0\0" and maga[0x2E8:0x2F0] == b"RNDTRE03" and clerigo[0x2D4:0x2DC] == b"BLUN04\0\0"
    assert [x[0x1C] for x in (maga, clerigo, morto)] == [7, 7, 0]
