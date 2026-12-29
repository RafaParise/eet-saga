import struct

import pytest

import armas_de_mao as a

T = {"esp": {5: [2, 4, -3]}, "atk": {5: [-1] * 50}, "thac0": [20 - i for i in range(20)] + [0], "forca": {18: [1, 2], 20: [3, 8], 22: [4, 10], 25: [7, 14]}}
X = {"ataques": 1, "mais": 0, "final": None, "dobra": False, "forca": None, "forca_mais": 0}
G = {"acerto": 0, "dado": 4.5, "bonus": 0, "fere": "corte", "forca": True}
NADA = {"dano": 0, "fixo": 0, "derruba": {}, "contra": 0}
ALVO = {"ca": 5, "res": {}}
FICHA = [11, 13, 12, 13, 14]
E = {"op": 12, "alvo": 2, "p1": 0, "p2": 0, "dur": 0, "chance": 1.0, "res": "", "n": 2, "lados": 6, "salva": 0, "bs": 0, "esp": 0}


def roda(x=None, g=None, extra=None, forca=18):
    return a.por_rodada({**X, **(x or {})}, {**G, **(g or {})}, 10, 5, T, forca, ALVO, {**NADA, **(extra or {})})


def sem(nome, tipo):
    raise AssertionError(f"nao devia ler {nome}.{tipo}")


def eff(op, p1=0, n=0, lados=0, a_=100, b=0):
    d = bytearray(0x110)
    d[:8] = b"EFF V2.0"
    struct.pack_into("<IIIiI", d, 0x10, op, 2, 0, p1, 0)
    struct.pack_into("<HH", d, 0x2C, a_, b)
    struct.pack_into("<II", d, 0x38, n, lados)
    return bytes(d)


def test_forca_da_arma_troca_a_do_heroi_so_se_for_maior():
    assert roda({"forca": 25})["golpe"] - roda()["golpe"] == 12
    assert roda({"forca": 18}, forca=22) == roda(forca=22)
    assert roda({"forca_mais": 2})["golpe"] - roda()["golpe"] == 6
    assert roda({"forca_mais": 9}, forca=22)["golpe"] == roda({"forca": 25})["golpe"]  # teto 25


def test_ataques_valor_final_nao_soma():
    assert roda()["ataques"] == 1.5 and roda({"ataques": 2})["ataques"] == 2.5
    assert roda({"mais": 1, "final": 1})["ataques"] == 1
    assert roda({"ataques": 5})["ataques"] == 5 and roda({"dobra": True})["ataques"] == 3


def test_resistencia_corta_a_arma_e_nao_o_extra():
    v = a.por_rodada(X, G, 10, 5, T, 18, {"ca": 5, "res": {"corte": 50}}, {**NADA, "dano": 10})
    assert v["golpe"] == round((4.5 + 4 + 2) / 2 + 10, 1)


def test_dano_extra_salvaguarda_e_quem_segura():
    assert a.soma([E], FICHA, sem)["dano"] == 7
    assert a.soma([{**E, "alvo": 1}], FICHA, sem)["dano"] == 0
    assert a.soma([{**E, "salva": 1}], FICHA, sem)["dano"] == 7 * 0.65  # magia 14: falha com 1 a 13
    assert a.soma([{**E, "salva": 1, "esp": 0x100}], FICHA, sem)["dano"] == 7 * (0.65 + 0.35 / 2)


def test_meia_rodada_vale_metade_e_morte_nao_tem_duracao():
    assert a.soma([{**E, "op": 45, "dur": 3}], FICHA, sem)["derruba"] == {"atordoa": 0.5}
    assert a.soma([{**E, "op": 45, "dur": 60}], FICHA, sem)["derruba"] == {"atordoa": 1}
    assert round(a.soma([{**E, "op": 13, "dur": 1, "chance": 0.1}], FICHA, sem)["derruba"]["mata"], 6) == 0.1


def test_arquivo_eff_entra_e_o_de_um_tipo_so_vai_para_contra():
    ler = lambda n, t: eff(12, 5) if (n, t) == ("fogo", "eff") else b""  # noqa: E731
    todos = a.soma([{**E, "op": 177, "res": "fogo", "p2": 2}], FICHA, ler)
    um = a.soma([{**E, "op": 177, "res": "fogo", "p1": 4, "p2": 3}], FICHA, ler)
    assert (todos["dano"], todos["contra"]) == (5, 0) and (um["dano"], um["contra"]) == (0, 5)


def test_morte_contra_um_tipo_nao_conta_como_derruba():
    r = a.soma([{**E, "op": 177, "res": "die", "p1": 4, "p2": 3}], FICHA, lambda n, t: eff(13))
    assert r["derruba"] == {} and "mata (so contra um tipo)" in r["outros"]


def linha(p, nome, rodada, duas=False, derruba=0, quem=("guerreiro",)):
    return {"nivel": 1, "arma": nome, "nome": nome, "pericia": p, "duas": duas, "quem": list(quem), "rodada": rodada, "derruba": derruba}


def test_referencia_e_quem_passa():
    v = [linha("longa", "a", 10), linha("adaga", "b", 10), linha("maca", "c", 20), linha("maca", "c", 18), linha("longa", "d", 10, derruba=30), linha("longa", "mago", 99, quem=())]
    ref = a.referencias(v)
    assert ref == {(1, False): 10}
    assert [(x["arma"], x["rodada"], x["mais"]) for x in a.acima(v, ref, 40, 25)] == [("c", 20, 100), ("d", 10, 0)]


def test_copia_com_o_luth_e_recusada():
    a.longe.sem_luth({"imoen"})
    with pytest.raises(SystemExit, match="SEM PROVA"):
        a.longe.sem_luth({"imoen", "uvnarm"})
