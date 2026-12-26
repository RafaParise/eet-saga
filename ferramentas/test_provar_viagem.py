from collections import Counter as C

import provar_viagem as t

ROTA = t.ROTAS[False]
LOG = " ".join(f"responde {f}" for f in ROTA["falas"])


def parada(area, itens, bau=()):
    return {"area": area, "itens": C(itens), "baus": {("BG1001.ARE", "IWD_Container"): list(bau)}, "ouro": 10, "fichas": {"Kivan": {"feitos": 1, "xp": 5}}}


def comparar(volta, monkeypatch):
    monkeypatch.setattr(t.c, "diferencas", lambda x, y: [])
    return t.comparar({"antes": parada("BG1001", ["SW1H04"]), "chegada": parada("ID1006", ["PLAT01"], ["SW1H04"]), "volta": volta}, LOG, ROTA)


def test_cobra_o_que_se_ganhou_no_icewind_dale(monkeypatch):
    assert comparar(parada("BG1001", ["PLAT01"], ["SW1H04"]), monkeypatch) == []
    assert comparar(parada("BG1001", [], ["SW1H04"]), monkeypatch) == ["sumiu {'PLAT01': 1}"]


def test_cobra_o_que_ficou_no_bau(monkeypatch):
    assert comparar(parada("BG1001", ["PLAT01"]), monkeypatch) == ["sumiu {'SW1H04': 1}"]


def test_nenhum_escape_depois_que_a_volta_comeca():
    """Escape na cena da volta deixa o jogo sem interface (pc-linux, 26/12): a prova so pode aperta-lo ate a fase vazia que vem antes da cena"""
    for rota in t.ROTAS.values() if isinstance(t.ROTAS, dict) else t.ROTAS:
        fs = [x for _, x in t.fases(rota)]
        cena = next(i for i, x in enumerate(fs, 1) if rota["cena"] in x)
        ps = t.passos(rota)
        ultimo = max(i for i, p in enumerate(ps) if p.startswith("pula:") or p == "tecla:Escape")
        assert ps[ultimo] == f"pula:UVREF.fase.{cena - 1}[.]" and fs[cena - 2] == ""
        assert t.fases(rota)[cena - 1][0] >= 6000
