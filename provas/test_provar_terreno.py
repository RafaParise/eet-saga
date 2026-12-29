"""o terreno predileto: a conta de cada parada, a tabela do kit e a ficha do fim"""
import collections
import struct

import provar_terreno as m

P = collections.namedtuple("P", "kit nome jeito")
PODERES = [P("X", "Longe da mata", "sempre"), P("K", "Outro", "dado"), P("K", "Longe da mata", "sempre"), P("K", "Terreno predileto", "menu"), P("K", "Terreno predileto", "menu"), P("K", "Terreno predileto", "sempre")]
B = {"aura": "UVKK02", "escolha1": "UVKK03", "escolha2": "UVKK04", "tres": "UVKK05"}


def lidos(valores):
    return {(k, n): (v, v) for k, v in enumerate(valores) for n in range(len(m.f.ESPERAS))}


def test_bases():
    assert m.bases(PODERES, {"K": "KK", "X": "XX"}, "K") == B


def test_conta_por_parada():
    assert m.julgar(lidos([85, 45, 95, 95, 45, 95, 85, 95]), 8, (85, 85)) == ([], [])
    assert m.julgar(lidos([105, 55, 115, 115, 55, 115, 105, 115]), 8, (105, 105), "STALKER") == ([], [])
    assert m.julgar(lidos([105, 65, 115, 115, 65, 115, 105, 115]), 8, (105, 105), "STALKER")[0]  # o bonus do kit escapou da metade
    assert m.julgar(lidos([85, 45, 95, 95, 55, 95, 85, 95]), 8, (85, 85))[0]  # o +10 que ficava na masmorra (leva 7)
    assert m.julgar(lidos([85, 45, 85, 95, 45, 95, 85, 95]), 8, (85, 85))[0]  # a escolha nao somou
    assert m.julgar(lidos([100] * 5), 18, (80, 80)) == ([], []) and m.julgar(lidos([90] * 5), 18, (80, 80))[0]
    assert m.julgar({}, 8, (80, 80))[1] and m.julgar(lidos([80] * 5), 18, None)[1]


def test_o_bonus_do_kit_nao_soma_duas_vezes():
    assert m.ler_log(["le 0 2 105 110 20 20 ."]) == {(0, 2): (105, 110)}


def test_tabela():
    t = m.tabela("2DA V1.0\n****\n 1 2 3 4 5 6 7 8 9 10 11 12 13\nA AP_UVKK02A **** **** **** **** **** **** GA_UVKK04 **** **** **** **** AP_UVKK05A\nB GA_UVKK03\n")
    assert m.julgar_tabela(t, B, False) == []
    t[2].add("AP_UVKK02A")  # renova-se a cada nivel: certo
    assert m.julgar_tabela(t, B, False) == []
    t[9].add("GA_UVKK04")
    t[3].add("AP_UVKK05A")
    assert m.julgar_tabela(t, B, False) == ["tabela: GA_UVKK04 tambem no nivel 9", "tabela: AP_UVKK05A tambem no nivel 3"]
    assert len(m.julgar_tabela(t, B, True)) == 3  # a porta da classe pede outros nomes


def ficha(efs=(), natos=()):
    b = bytearray(0x2D4)
    conhecidas = b"".join(n.encode().ljust(8, b"\0") + struct.pack("<HH", 0, 2) for n in natos)
    struct.pack_into("<6I", b, 0x2A0, len(b), len(natos), 0, 0, 0, 0)
    b += conhecidas
    struct.pack_into("<II", b, 0x2C4, len(b), len(efs))
    for op, p1, fonte in efs:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        struct.pack_into("<i", e, 0x14, p1)
        e[0x8C:0x94] = fonte.encode().ljust(8, b"\0")
        b += e
    return bytes(b)


def test_ficha():
    antes, aura = ficha(natos=("UVKK03", "UVKK04")), (272, 6, "UVKK02A")
    assert m.julgar_ficha(antes, ficha([aura, (190, 1, "UVKK02D")]), 8, B) == []
    assert m.julgar_ficha(antes, ficha([aura, (190, 1, "UVKK02D"), (190, 1, "UVKK02C")]), 18, B) == []
    assert len(m.julgar_ficha(ficha(), ficha([aura, aura], ("UVKK03",)), 8, B)) == 5


def test_patrulheiro_e_fases():
    g = bytearray(0x400)
    struct.pack_into("<I", g, 0x20, 0x40)
    struct.pack_into("<I", g, 0x44, 0x80)
    n = m.patrulheiro(bytes(g), 8)
    assert (n[0x80 + 0x273], n[0x80 + 0x234], n[0x80 + 0x45]) == (12, 8, 80)
    x = [y for _, y in m.fases(lambda s: s, "STALKER", 8, B)]
    assert any("AddKit(STALKER)" in y for y in x) and any('"UVKK03A"' in y for y in x) and any('"UVKK04B"' in y for y in x)
    x = [y for _, y in m.fases(lambda s: s, "RANGER", 18, B)]
    assert not any("AddKit" in y for y in x) and any('"UVKK05B"' in y for y in x)
