import struct

import pytest

import itens_de_conjurador as c
import itens_vestidos as iv

E = {"op": 0, "alvo": 1, "p1": 0, "p2": 0, "dur": 0, "chance": 1.0, "res": "", "n": 0, "lados": 0, "salva": 0, "bs": 0, "esp": 0}
BASE = [4, 4, 3, 2, 2, 0, 0, 0, 0]
TEMPOS = [[1], [2], [3], [4], [5], [6], [7], [8], [9]]


def ef(op, p1, p2, res=""):
    return {**E, "op": op, "p1": p1, "p2": p2, "res": res}


def x(*efs, classe="mago"):
    return c.conjurar([ef(*e) for e in efs], classe)


def test_dobrar_ate_o_nivel_e_dobrar_so_o_nivel():
    assert c.espacos(x((42, 2, 0)), BASE, None) == [8, 8, 3, 2, 2, 0, 0, 0, 0]
    assert c.espacos(x((42, 5, 512)), BASE, None) == [4, 4, 3, 2, 4, 0, 0, 0, 0]


def test_espaco_a_mais_so_onde_ja_ha_magia_e_varios_niveis_no_mesmo_efeito():
    assert c.espacos(x((42, 1, 0b110001)), BASE, None) == [5, 4, 3, 2, 3, 0, 0, 0, 0]


def test_efeito_de_clerigo_nao_ajuda_mago():
    assert c.espacos(x((62, 2, 1)), BASE, None) == BASE
    assert c.espacos(x((62, 2, 1), classe="clerigo"), BASE, None)[0] == 6


def test_sabedoria_da_magia_so_ao_clerigo_e_troca_a_linha_da_tabela():
    tab = {18: [2, 2, 1, 1], 19: [3, 2, 2, 1], 25: [4, 3, 3, 3, 3, 3, 1]}
    um = x((49, 1, 0), classe="clerigo")
    assert c.espacos(x(classe="clerigo"), BASE, tab) == [6, 6, 4, 3, 2, 0, 0, 0, 0]
    assert c.espacos(um, BASE, tab) == [7, 6, 5, 3, 2, 0, 0, 0, 0]
    assert c.espacos(x((49, 9, 0), classe="clerigo"), BASE, tab)[5] == 0  # teto 25, e nivel sem espaco segue sem
    assert c.espacos(um, BASE, None) == BASE


def test_porcentagem_pesa_o_nivel_da_magia_e_desconta_a_falha():
    assert c.medir_magia(x((42, 1, 1)), BASE, TEMPOS, None)[0] == round(100 / 39)
    assert c.medir_magia(x((42, 1, 16)), BASE, TEMPOS, None)[0] == round(500 / 39)
    assert c.medir_magia(x((60, 75, 0)), BASE, TEMPOS, None)[0] == -75
    assert c.medir_magia(x((60, 75, 1)), BASE, TEMPOS, None)[0] == 0


def test_sem_magia_no_dia_nao_mede():
    assert c.medir_magia(x((42, 3, 1), (189, 4, 0)), [0] * 9, TEMPOS, None) == (0, 0, 0)


def test_tempo_tira_fixa_e_teto_sem_passar_de_zero():
    assert c.tempo(x((189, 4, 0)), 3) == 0 and c.tempo(x((189, 4, 0)), 9) == 5
    assert c.tempo(x((189, 1, 1)), 9) == 1 and c.tempo(x((189, 3, 2)), 2) == 2 and c.tempo(x((189, 3, 2)), 9) == 3
    assert c.tempo(x((189, -2, 0)), 9) == 10
    assert c.medir_magia(x((189, 10, 0)), BASE, TEMPOS, None)[1] == 100


def test_nivel_de_conjurador_e_da_classe_certa():
    assert x((191, 2, 0))["nivel"] == 2 and x((191, 2, 1))["nivel"] == 0
    assert x((191, 2, 1), classe="druida")["nivel"] == 2


@pytest.mark.parametrize("tipo, mago, clerigo", [(0, True, False), (1, False, True), (2, False, False), (3, True, True)])
def test_quem_o_item_impede_de_conjurar(tipo, mago, clerigo):
    assert x((145, 0, tipo))["impede"] is mago
    assert x((145, 0, tipo), classe="clerigo")["impede"] is clerigo


def test_arquivo_eff_vale_so_para_a_classe_dele():
    d = bytearray(0x110)
    d[:8] = b"EFF V2.0"
    struct.pack_into("<IIIiI", d, 0x10, 191, 1, 0, 3, 0)
    struct.pack_into("<HH", d, 0x2C, 100, 0)
    ler = lambda n, t: bytes(d)  # noqa: E731
    for ids, classe, vale in ((1, "mago", True), (1, "bardo", False), (5, "bardo", True), (0, "clerigo", True)):
        assert [e["op"] for e in c.abrir([ef(177, ids, 5, "a")], ler, classe)] == ([191] if vale else [])


def test_acima_compara_na_classe_e_no_lugar():
    um = {"classe": "mago", "nivel": 10, "lugar": "anel", **dict.fromkeys(c.MEDIDAS, 0), "IMUNE": []}
    linhas = [{**um, "arq": f"a{i}", "nome": f"n{i}", "MAGIAS": 10} for i in range(5)] + [{**um, "arq": "b", "nome": "b", "MAGIAS": 90}]
    lim = {**dict.fromkeys(c.MEDIDAS, 25), "MAGIAS": 40}
    assert [(z["arq"], z["por"]) for z in c.acima(linhas, c.referencias(linhas), lim)] == [("b", {"MAGIAS": 73})]


def test_vida_da_classe_entra_na_conta_do_que_aguenta():
    t = {"esp": {0: [0, 0]}, "atk": {0: [0] * 50}, "thac0": [20] * 20, "forca": {10: [0, 0]}, "des": {16: [0, 0, 0]}, "salva": [[14] * 50] * 5}
    m = lambda vida: iv.medidas(iv.nada(), 20, t, 10, {"ca": 5, "res": {"corte": 0}}, 5, pontos=0, vida=vida)[1]  # noqa: E731
    assert m((4.5, 10, 1)) / m((7.5, 9, 3)) == pytest.approx(55 / 100.5)
