import struct

import provar_descanso as t

GS = {"rduva": (1, ["x"] * 8), "rduvb": (1, ["x"] * 8)}
BANDO = {"quem": ["rduva", "rduvb"], "base": 5, "max": 5, "modo": 0xA0}
MISTO = {"quem": ["x", "y"], "base": 2, "max": 3, "modo": 0x60}


def poder(_):
    return 6


def fila(j, n):
    return [(j, i, 10) for i in range(n)]


def test_bandos():
    assert t.julgar({"UVD01": fila(0, 5), "UVD02": fila(1, 5)}, BANDO, GS, poder, 6)[1] == []  # verba 30: 1 + 5 x 6
    assert "a conta da 5" in t.julgar({"UVD01": fila(0, 1), "UVD02": fila(1, 5)}, BANDO, GS, poder, 6)[1][0]
    assert "mais de um bando" in t.julgar({"UVD01": fila(0, 5) + fila(1, 5)}, BANDO, GS, poder, 6)[1][0]
    assert "so um tipo" in t.julgar({"UVD01": fila(0, 5)}, BANDO, GS, poder, 6)[1][0]


def test_mistura():
    dois = [(0, 0, 10), (1, 0, 10)]
    assert t.julgar({"UVD11": dois, "UVD12": dois[:1]}, MISTO, GS, poder, 6)[1] == []
    assert "o maximo e 3" in t.julgar({"UVD11": dois * 2}, MISTO, GS, poder, 6)[1][0]
    assert "nenhuma noite" in t.julgar({f"UVD1{k}": dois[:1] * 2 for k in range(9)}, MISTO, GS, poder, 6)[1][0]
    assert "ninguem veio" in t.julgar({"UVD11": [], "UVD12": dois}, MISTO, GS, poder, 6)[1][0]


def test_verba_curta_quase_nao_mistura():
    """as quatro da ID9700 com seis de nivel 1 (verba 12), contadas a mao: 2/7 (2/7 + 2/7 x 2/7) comecando pela mais fraca + 2/7 x 2/7 comecando pela segunda"""
    poderes, pesos = [2, 7, 12, 14], [20, 20, 10, 20]
    assert abs(t.chance_mistura(poderes, pesos, 12, 5) - (2 / 7 * (2 / 7 + 4 / 49) + 4 / 49)) < 1e-9
    assert t.chance_mistura(poderes, pesos, 60, 5) > 0.9 and t.chance_mistura([2, 2], [1, 1], 2, 5) == 0
    lista = {"quem": list("abcd"), "base": 2, "max": 5, "modo": 0x60, "pesos": pesos}
    linhas, ruim = t.julgar({f"UVD1{k}": [(0, 0, 307)] for k in range(4)}, lista, GS, lambda c: poderes["abcd".index(c)], 6)
    assert ruim == [] and "nao e defeito" in linhas[-1]
    assert t.julgar({f"UVD1{k}": [(0, 0, 307)] * 3 for k in range(4)}, lista, GS, lambda c: poderes["abcd".index(c)], 30)[1]


def test_dorme_pelo_botao():
    tudo = " ".join(x for _, x in t.fases(["UVD01"]))
    assert "OnRestButtonClick" in tudo and "RestParty" not in tudo


def test_clone_sem_ninguem_e_com_grupo_que_o_motor_aceita():
    a = bytearray(0x11C + 0xE4)
    struct.pack_into("<I", a, 0xC0, 0x11C)
    struct.pack_into("<H", a, 0x58, 9)
    struct.pack_into("<I", a, 0x64, 4)
    z = 0x11C
    a[z + 0x48:z + 0x58] = b"RDUVA\0\0\0BICHO\0\0\0"
    struct.pack_into("<HH", a, z + 0x98, 2, 5)

    class M:
        def ler(self, *_):
            return bytes(0x2D4)
    novo, fichas, colunas = t.clone(bytes(a), M(), GS, 0)
    assert t.descanso(novo)["quem"] == ["rdv00", "ud010"] and colunas == {"rdv00": (1, [f"ud00{i}" for i in range(8)])} and len(fichas) == 9
    assert {f[0x270] for f in fichas.values()} == {t.NEUTRO}
    assert struct.unpack_from("<H", novo, 0x58)[0] == 0 and struct.unpack_from("<I", novo, 0x64)[0] == 0 and struct.unpack_from("<HHH", novo, z + 0xA6) == (1, 100, 100) and struct.unpack_from("<H", novo, z + 0xAC)[0] & t.UMA_VEZ


def test_quem_nao_dormiu_nao_prova_nada():
    log = "UVREF deita UVD01 Dia 0\nHora 7\nUVREF visto UVD01 Dia 0\nHora 7\nUVREF deita UVD02 Dia 0\nHora 7\nUVREF visto UVD02 Dia 0\nHora 15\n"
    assert t.sem_sono(log) == ["UVD01"]


def test_insiste_no_botao_e_so_um_encontro_por_area():
    assert sum("OnRestButtonClick" in x for _, x in t.fases(["UVD01"])) == t.TENTA > 1
