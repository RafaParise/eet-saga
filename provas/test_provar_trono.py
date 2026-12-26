import collections
import copy

import provar_trono as t


def lida(area, **m):
    x = {"area": area, "ouro": 100, "fichas": {"a": {"xp": 5, "feitos": (1, 2)}}, "itens": collections.Counter({"SW1H16": 1}), "baus": {}, "bolsa": collections.Counter({"POTN52": 3})}
    return copy.deepcopy(x) | m


def test_acusa_o_que_some_e_aceita_o_que_o_trono_da(monkeypatch):
    monkeypatch.setattr(t.pp.c, "diferencas", lambda x, y: [])
    antes = lida("AR0700")
    assert t.comparar(antes, lida("AR4000", ouro=150, itens=collections.Counter({"SW1H16": 1, "AMUL27": 1}))) == []
    assert len(t.comparar(antes, lida("AR0700", ouro=1, itens=collections.Counter(), bolsa=None))) == 4
    assert t.comparar(antes, lida("AR4000", fichas={"a": {"xp": 4, "feitos": (1, 2)}})) == ["a: xp 5 -> 4"]


def test_a_cena_e_a_do_jogo_e_salva_antes_e_depois():
    for convidados in (False, True):
        f = [x for _, x in t.fases(convidados)]
        assert "CUT100A" in f[4] and "SaveGame" in f[3] and "SaveGame" in f[5] and ("AddFamiliar" in f[2]) == convidados


def test_convidado_que_fica_para_tras():
    def s(area, **x):
        return {"equipe": {"Player1": {"area": area}}, "fora": {q: {"area": area, "ea": 3, "itens": ["SW1H16"]} | x for q in t.DOIS}}
    assert t.comparar_convidados(s("AR0700"), s("AR4000")) == []
    assert all("não chegou" in x for x in t.comparar_convidados(s("AR0700"), s("AR0700")))
    assert all(x.startswith("SEM PROVA") for x in t.comparar_convidados(s("AR0700", ea=128), s("AR4000")))
    assert len(t.comparar_convidados(s("AR0700"), s("AR4000", itens=[]))) == 2
