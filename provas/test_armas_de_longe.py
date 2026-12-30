import struct

import armas_de_longe as a

T = {"esp": {1: [0, 0, 0], 2: [1, 2, 0], 5: [2, 4, -3]}, "atk": {1: [0] * 6 + [-1] * 6 + [1] * 38, 2: [-1] * 6 + [1] * 6 + [-2] * 38, 5: [-1] * 6 + [1] * 6 + [-2] * 38},
     "thac0": [20 - i for i in range(20)] + [0], "forca": {18: [1, 2], 19: [3, 7]}, "exc": {0: [0, 0], 100: [2, 4]}, "des": {18: [2, 2, -4]}}
ALVO = {"ca": 5, "res": {}}
ARCO = {"ataques": 2, "mais": 0, "acerto": 0, "dano": 0}
FUNDA = {**ARCO, "ataques": 1}
G = {"acerto": 0, "dado": 0, "bonus": 0, "extra": 0, "fere": "dist", "forca_dano": False, "forca_acerto": False}
FLECHA, BALA = {**G, "dado": 3.5}, {**G, "dado": 2.5, "bonus": 1}


def test_bytes_do_motor():
    assert [a.ataques_do_byte(v) for v in (1, 3, 6, 8, 10)] == [1, 3, 0.5, 2.5, 4.5]
    assert [a.ataques_da_tabela(v) for v in (0, -1, 1, -2)] == [0, 0.5, 1, 1.5]


def test_chance_tem_piso_e_teto():
    assert a.chance(20, 10) == 0.55 and a.chance(20, -30) == 0.05 and a.chance(0, 10) == 0.95


def test_arco_no_nivel_1():
    v = a.por_rodada(ARCO, G, FLECHA, 1, 2, T, (18, 0, 18), ALVO)
    assert v == (round(2.5 * 0.45 * 5.5, 1), 2.5, 0.45, 5.5)  # acerto: 20 - 1 da pericia - 2 da destreza = 17, contra CA 5


def test_forca_so_onde_o_item_liga():
    com = a.por_rodada(FUNDA, {**G, "forca_dano": True}, BALA, 1, 1, T, (18, 100, 18), ALVO)
    sem = a.por_rodada(FUNDA, G, BALA, 1, 1, T, (18, 100, 18), ALVO)
    assert com[3] - sem[3] == 6 and com[2] == sem[2]


def test_teto_de_cinco_ataques_e_resistencia():
    v = a.por_rodada({**ARCO, "ataques": 5}, G, {**FLECHA, "extra": 2}, 20, 5, T, (18, 0, 18), {"ca": 0, "res": {"dist": 50}})
    assert v[1] == 5 and v[3] == round((3.5 + 4) / 2 + 2, 1)  # o dano extra nao e da flecha: a resistencia dela nao o corta


def test_quem_nao_existe_reprova():
    d = {t: {"rodada": 10} for t in a.TIPOS}
    assert a.abaixo(d, 20) == {}
    d["funda"] = {"rodada": 7}
    del d["dardo"]
    assert a.abaixo(d, 20) == {"funda": 30, "dardo": None}


def test_a_municao_contada_nao_vale_como_sem_fim():
    x = {"nivel": 1, "pontos": 1, "tipo": "funda", "rodada": 9, "dura": False}
    assert a.melhores([x], True) == {} and a.melhores([x], False)[1, 1]["funda"] is x


def efeito(dados=(2, 6), salva=0, especial=0, chance=(100, 0), p1=0):
    d = bytearray(0x30)
    struct.pack_into("<HBBiI", d, 0, 12, 2, 0, p1, 0)
    d[0x12], d[0x13] = chance
    struct.pack_into("<IIIiI", d, 0x1C, *dados, salva, 0, especial)
    return bytes(d)


def test_dano_extra():
    assert a.dano_extra(efeito(), 0) == (7, 0)
    assert a.dano_extra(efeito(salva=2), 0) == (3.5, 0)
    assert a.dano_extra(efeito(salva=2, especial=0x100), 0) == (5.25, 0)
    assert a.dano_extra(efeito(salva=0x1000001), 0) == (0, 3.5), "a explosao nao pega o alvo direto"
    assert a.dano_extra(efeito(chance=(49, 0)), 0) == (3.5, 0)
    assert a.dano_extra(efeito(dados=(0, 0), p1=-8), 0) == (0, 0)


def test_marcador_de_sempre_acerta_nao_e_bonus():
    v = a.por_rodada(ARCO, G, {**FLECHA, "acerto": a.SEMPRE_ACERTA}, 1, 1, T, (18, 0, 18), {"ca": -30, "res": {}})
    assert v[2] == 0.95 and v[3] == 3.5


def test_o_que_nao_acumula_conta_uma_vez_por_rodada():
    v = a.por_rodada({**ARCO, "ataques": 5}, G, {**G, "fixo": 10}, 20, 1, T, (18, 0, 18), {"ca": 10, "res": {}})
    assert v[0] == 10, "cinco tiros da mesma seta que queima nao queimam cinco vezes"


def test_mediana_ignora_o_item_raro_e_o_nome_repetido():
    ls = [{"nivel": 1, "pontos": 1, "tipo": "funda", "rodada": r, "dura": True, "nome": n} for n, r in (("a", 10), ("a", 9), ("b", 11), ("c", 12), ("d", 13), ("raro", 99))]
    assert a.medianas(ls, True)[1, 1]["funda"] == 12


def test_leitor_sem_o_luth_esconde_so_os_roteiros_dele(monkeypatch):
    import pytest
    monkeypatch.setattr(a.Leitor, "__init__", lambda self, p: None)
    monkeypatch.setattr(a.Leitor, "nomes", lambda self, e: ["imoen", "uvnarm"])
    monkeypatch.setattr(a.Leitor, "ler", lambda self, n, e: b"x")
    l = a.SemLuth("jogo")
    assert l.nomes("cre") == ["imoen"] and l.nomes("itm") == ["imoen", "uvnarm"]
    assert l.ler("ID1006", "bcs") == b"" and l.ler("id1006", "are") == l.ler("fciwdelm", "dlg") == b"x"
    a.sem_luth(set(l.nomes("cre")))
    with pytest.raises(SystemExit):
        a.sem_luth(set(a.Leitor("jogo").nomes("cre")))
