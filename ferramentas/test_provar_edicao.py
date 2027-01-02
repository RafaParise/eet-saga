"""provar_edicao.julgar: o que o jogo faz nas duas fichas nao e da edicao; o que so a editada tem, ou perdeu, e."""
from collections import Counter

import provar_edicao as e


def f(xp=100, con=18, sabe=(), memo=(), efeitos=()):
    return {"vida max": 87, "niveis": (11, 0, 0), "atributos": (18, 0, 18, 18, 18, con, 18), "xp": xp, "sabe": Counter(sabe), "memo": Counter(memo), "efeitos": Counter(efeitos)}


PURO, EDITADO = f(sabe=["SPCL621"]), f(xp=150, con=17, sabe=["SPCL621", "SPWI204"])
JOGO = {"memo": ["UVTD02"], "efeitos": [(328, 0, "UVLV00")]}  # o que o mod entrega a qualquer uma das duas
CERTA = (f(sabe=["UVTD01"], **JOGO), f(xp=150, con=17, sabe=["UVTD01", "SPWI204"], **JOGO), {"BDBOOK09": 1})


def test_o_que_o_jogo_faz_nas_duas_nao_e_da_edicao():
    assert e.julgar(PURO, EDITADO, [CERTA, CERTA]) == []


def test_mudanca_so_na_editada_reprova():
    estragada = f(xp=150, con=17, sabe=["UVTD01", "SPWI204"], memo=["UVTD02"], efeitos=[(328, 0, "UVLV00"), (328, 0, "UVLV00")])
    assert [x[:17] for x in e.julgar(PURO, EDITADO, [CERTA, (CERTA[0], estragada, CERTA[2])])] == ["partida 2: a mais"]


def test_edicao_que_o_jogo_desfez_reprova():
    desfeita = f(xp=150, con=18, sabe=["UVTD01", "SPWI204"], **JOGO)
    assert any("falta da edicao: atributos" in x for x in e.julgar(PURO, EDITADO, [(CERTA[0], desfeita, CERTA[2])]))


def test_xp_e_item_perdidos_reprovam():
    sem_xp = {**CERTA[1], "xp": 100}
    ruim = e.julgar(PURO, EDITADO, [(CERTA[0], sem_xp, {})])
    assert len(ruim) == 2 and "xp" in ruim[0] and "item sumiu" in ruim[1]


def test_xp_ganha_jogando_nas_duas_passa():
    assert e.julgar(PURO, EDITADO, [({**CERTA[0], "xp": 120}, {**CERTA[1], "xp": 170}, CERTA[2])]) == []


def test_a_barreira_da_aura_nao_conta_e_outro_efeito_conta():
    x = f(efeitos=[(318, 0, "UVTD06V"), (324, 0, "UVTD06V"), (272, 6, "UVTD06A")])
    assert e.sem_pulso(x)["efeitos"] == Counter([(272, 6, "UVTD06A")]) and len(x["efeitos"]) == 3
