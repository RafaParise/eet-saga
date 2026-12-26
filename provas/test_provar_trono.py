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
    f = [x for _, x in t.fases()]
    assert "CUT100A" in f[2] and "SaveGame" in f[1] and "SaveGame" in f[3]
