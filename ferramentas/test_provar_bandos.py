import struct

import provar_bandos as t

TEXTO = "2DA V1.0\n0\n           UVA UVB\nDifficulty 1 1\n1 bandit wolf\n2 uvencbc wolf\n3 uvencbm *\n"


class M:
    def ler(self, nome, ext):
        b = bytearray(0x2D4)
        struct.pack_into("<I", b, 0x18, 6)
        return bytes(b)


GS = t.grupos(TEXTO)
PTS = [{"quem": ["uva", "uvb"], "base": 534}, {"quem": ["wolf"], "base": 1}]


def test_le_e_acrescenta_colunas():
    assert GS == {"uva": (1, ["bandit", "uvencbc", "uvencbm"]), "uvb": (1, ["wolf", "wolf"])}
    novo = t.grupos(t.com_colunas(TEXTO, {"ub000": (1, ["ub0000", "ub0001"])}))
    assert novo["ub000"] == (1, ["ub0000", "ub0001"]) and {k: novo[k] for k in GS} == GS


def test_a_conta_comeca_no_difficulty():
    assert t.quantos(1, [6] * 8, 32) == 6 and t.quantos(48, [6] * 8, 31) == 1 and t.quantos(1, [6] * 8, 96) == 8


def julga(gente, soma):
    return t.julgar({"UVB1": gente, "UVB2": [(0, 1, 0, False)]}, PTS, GS, M(), soma)


def test_certo_e_os_defeitos():
    assert julga([(0, 0, 0, False), (0, 0, 1, True)], 2)[1] == []  # verba 10: dois
    assert "a conta para no 2o" in julga([(0, 0, 0, False), (0, 0, 1, True), (0, 0, 2, True)], 2)[1][0]
    assert "mais de um bando" in julga([(0, 0, 0, False), (0, 1, 0, False)], 2)[1][0]


def test_conjurador_mudo_se_julga_na_soma_dos_casos():
    _, ruim, magia = julga([(0, 0, 0, False), (0, 0, 1, False)], 2)
    c = next(iter(magia))
    assert ruim == [] and "nunca lancou" in t.sem_magia([magia])[0]  # calado em tudo: reprova
    assert t.sem_magia([magia, {c: [5, 5]}]) == [] and t.sem_magia([]) == []


def test_quem_faltou_se_anota_sem_reprovar():
    linhas, ruim, _ = julga([(0, 0, 1, True)], 2)
    assert ruim == [] and "faltou [1]" in linhas[0]


def test_sem_bando_nenhum_reprova():
    assert "nenhum bando" in t.julgar({"UVB1": [(1, 0, 0, False)]}, PTS, GS, M(), 2)[1][0]


def test_magia_gasta():
    cre = bytearray(0x2D4) + b"SPPR101\0" + struct.pack("<HH", 1, 0)
    struct.pack_into("<II", cre, 0x2B0, 0x2D4, 1)
    assert not t.gastou(bytes(cre))
    cre[0x2D4 + 8] = 0
    assert t.gastou(bytes(cre))


def test_grupo_sem_rd_e_ficha_para_o_motor():
    assert t.sem_rd(GS, [["uva", "wolf"]]) == ["uva"] and t.sem_rd({"rduva": (1, [])}, [["rduva", "wolf"]]) == []


def test_a_viagem_leva_um_por_um_e_o_registro_diz_a_area_de_verdade():
    pts = [{"x": 1000, "y": 1000}, {"x": 3000, "y": 500}]
    lua = "\n".join(x for _, x in t.fases(pts, (4000, 2000), ["UVB1", "UVB2"]))
    assert all(lua.count(f'ActionOverride(Player{i},LeaveAreaLUA("UVB2"') == 1 for i in range(1, 7)) and "MoveToArea" not in lua
    assert lua.count("currentAreaResref") == 2


def test_o_lugar_fica_a_tantos_passos_para_o_lado_do_meio():
    assert t.longe_de({"x": 1000, "y": 1000}, (4000, 2000), 650) == (1650, 1000) and t.longe_de({"x": 2000, "y": 2000}, (4000, 2000), 400) == (2000, 1700)
