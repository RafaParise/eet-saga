import struct

import provar_encontros as t


def area(*pts):
    a = bytearray(0x11C)
    a[:8] = b"AREAV1.0"
    struct.pack_into("<II", a, 0x60, 0x11C, len(pts))
    for quem, base, mx in pts:
        z = bytearray(200)
        for j, c in enumerate(quem):
            z[0x24 + 8 * j:0x2C + 8 * j] = c.encode().ljust(8, b"\0")
        struct.pack_into("<HH", z, 0x74, len(quem), base)
        struct.pack_into("<HHIHH", z, 0x84, mx, 1, 0x1F, 85, 85)
        a += z
    return bytes(a)


class L:
    def ler(self, nome, tipo):
        return b"CRE V1.0" + bytes(0x10) + struct.pack("<I", 4) + bytes(0x300)


def test_o_clone_so_muda_o_nome_da_criatura():
    d = area((["WOLF", "XVART"], 200, 6))
    a, fichas = t.clone(d, L(), False)
    z, y = t.pontos(d)[0], t.pontos(a)[0]
    assert y.pop("quem") == ["uve000", "uve001"] and z.pop("quem") == ["wolf", "xvart"] and y == z
    assert fichas["uve001.cre"][0x280:0x287] == b"UVE001\0" and fichas["uve001.cre"][:0x280] == L().ler("", "")[:0x280]


def test_a_area_da_conta_tem_base_crescente_e_sem_sorteio():
    a, _ = t.clone(area((["WOLF", "XVART"], 200, 6), (["WOLF"], 1, 2)), L(), True)
    assert [(x["base"], x["max"], len(x["quem"]), x["dia"], x["hora"]) for x in t.pontos(a)] == [(b, 20, 1, 100, 0xFFFFFFFF) for b in t.BASES[:2]]


def test_le_o_caso():
    assert t.ler_caso("6n1") == (6, 0, 1, 1) and t.ler_caso("6+2n1c20") == (6, 2, 1, 20)


def test_a_formula_do_motor():
    """conferida com o piloto de 26/12: seis de nivel 1 (soma 6), base 200, gibberling de poder 4 = 3; lobo de poder 7 = 1"""
    poder = {"gibber2": 4, "wolf": 7, "bandit": 6}
    pt = lambda quem, base, mx: {"quem": quem, "base": base, "max": mx}  # noqa: E731
    assert t.previsto(pt(["gibber2", "wolf"], 200, 4), poder, 6) == {3, 1}
    assert t.previsto(pt(["gibber2"], 1, 8), poder, 6) == {1}  # sem verba sai uma, nunca zero
    assert t.previsto(pt(["gibber2"], 200, 6), poder, 30) == {6}  # o maximo do ponto segura
    assert t.previsto(pt(["bandit"], 200, 10), poder, 6) == {2}


def test_ponto_que_nao_disparou_so_e_defeito_na_area_de_conta():
    from collections import Counter, defaultdict
    pts, poder = [{"quem": ["wolf"], "base": 200, "max": 3}], {"wolf": 7, t.BICHO: 4}
    lido = lambda conta, entrada: {"UVF1": defaultdict(Counter, {0: Counter({0: conta})}), "UVE1": defaultdict(Counter, {0: Counter({0: entrada})})}  # noqa: E731
    assert t.fora_da_formula(pts, poder, lido(1, 0), 6) == [] == t.fora_da_formula(pts, poder, lido(1, 1), 6)
    assert len(t.fora_da_formula(pts, poder, lido(0, 2), 6)) == 2


def test_a_equipe_para_onde_o_ponto_sente_e_ela_nao_ve():
    import re
    pts = [{"x": 1000, "y": 1000}]
    fs = " ".join(x for _, x in t.fases(pts, (4000, 1000), 0, 1, ["UVF1", "UVE1", "UVE2"]))
    x, y = map(int, re.search(r"JumpToPoint\(\[(-?\d+)\.(-?\d+)\]\)", fs).groups())
    d2 = (x - 1000) ** 2 + (y - 1000) ** 2 * 16 / 9
    assert 600 ** 2 < d2 < 800 ** 2
    assert fs.index("UVE1") < fs.index("AdvanceTime") < fs.index("UVE2")
