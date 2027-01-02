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


def test_familiar_que_some_na_passagem():
    def s(area, n=3):
        return {"fora": {f"uvfam{i}": {"area": area, "ea": 3, "itens": []} for i in range(n)} | {"Keldorn": {"area": area, "ea": 3, "itens": []}}}
    assert t.comparar_familiares(s("AR0700"), s("AR4000")) == []
    assert len(t.comparar_familiares(s("AR0700"), s("AR4000", 0))) == 3 and t.comparar_familiares(s("AR0700", 1), s("AR4000"))[0].startswith("SEM PROVA")
    f = [x for _, x in t.fases(True, True)]
    assert ["SPWI123" in x for x in f[:5]] == [False, True, True, True, False] and "CUT100A" in f[8]
    assert "log:UVREF.faz.8[.]" in t.passos(True) and "SaveGame" in f[7] and "log:UVREF.faz.4[.]" in t.passos()


def test_vida_extra_da_idade_nova():
    sobe, cai = "a: vida max 22 -> 34", "b: vida max 22 -> 10"
    assert t.vida_certa([sobe], 1) == [] and t.vida_certa([cai], 0) == [cai]
    assert t.vida_certa([sobe, cai], 2) == [cai, "a vida extra subiu em 1 dono(s), esperava 2"]


def test_familiar_que_viaja_na_mochila():
    """26/12: a primeira versão deixou o familiar no chão E na mochila, e a prova só acusou o item velho."""
    C = collections.Counter

    def g(area, vida):
        return {"fora": {"uvfam1": {"area": area, "vida": vida}}}
    certo = [{"itens": C(UVF121=1)}, {"itens": C()}]
    assert t.comparar_mochila(certo, [g("", 24), g("AR4000", 48)]) == []
    assert len(t.comparar_mochila([certo[0], {"itens": C(UVF201=1)}], [g("", 24), g("AR4000", 48)])) == 1
    assert len(t.comparar_mochila(certo, [g("AR0700", 24), g("AR4000", 24)])) == 2
    f = [x for _, x in t.fases(True, True, True)]
    assert "uvf121" in f[7] and "SaveGame" in f[8] and "CUT100A" in f[9] and "SaveGame" in f[10] and "log:UVREF.faz.9[.]" in t.passos(True, True)


def test_morta_entra_na_conta_das_fases_e_tem_de_chegar_morta():
    import provar_trono as m
    assert len(m.fases(True, morta=True)) == len(m.fases(True)) + 1 and "faz.5[.]" in " ".join(m.passos(morta=True))
    antes = {m.MORTA: [("AR0700", True)]}
    assert m.comparar_morta(antes, {m.MORTA: [("AR4000", True)]}) == []
    for ruim in ({}, {m.MORTA: [("AR0700", True)]}, {m.MORTA: [("AR4000", False)]}, {m.MORTA: [("AR4000", True)] * 2}):
        assert m.comparar_morta(antes, ruim)
    assert m.comparar_morta({}, {})[0].startswith("SEM PROVA")


def test_so_ha_dono_com_familiar_chamado():
    from types import SimpleNamespace as N
    assert [t.donos(N(familiares=f, consertado=False, instalado=True)) for f in (False, True)] == [0, 3]
