"""racas_tracos.py (P191): reprova nos dois sentidos, e a tabela inteira tem fonte."""
import json

import racas_tracos as t


def test_reprova_nos_dois_sentidos():
    tab = {"fontes": {"f": "livro"}, "tracos": {"A": {"x": [1, "f"]}, "B": {"y": [2, None]}}, "nao_cabe": {}}
    assert t.comparar({"A": {"x": 1}, "B": {"y": 2}}, tab) == ["B: y = 2, falta achar a fonte"]
    ruim = t.comparar({"A": {"x": 3, "z": 1}, "C": {}}, tab)
    assert [r for r in ruim if r.startswith("A:")] == ["A: x = 3 no jogo, a fonte da 1", "A: z = 1 no jogo, sem fonte na tabela"]
    assert "C: raca do jogo fora da tabela" in ruim and "B: na tabela, e o jogo nao tem" in ruim


def test_a_tabela_tem_fonte_para_tudo():
    tab = json.loads((t.DOCS / "racas-tracos.json").read_text(encoding="utf-8"))
    sem = [(r, k) for r, x in tab["tracos"].items() for k, (_, f) in x.items() if f not in tab["fontes"]]
    assert sem == [] and len(tab["tracos"]) >= 37 and "falta achar" not in t.md(tab)


def test_poderes_do_ogro_mago_contam_juntos():
    assert t.arrumar({"Ogro mago": {"poder UVOGAS": 1, "poder Forma Gasosa (nível 1)": 1, "poder Dormir (nível 3)": 1, "a": 1}}) == {"Ogro mago": {"a": 1, "poderes por nível": 2}}


def test_poder_que_o_enxuga_juntou_volta_ao_nome_da_tabela():
    tab = {"tracos": {"tiefling": {"poder SRBLIND": [1, "f"]}, "gnomo": {"poder SPDM101": [1, "f"]}}}
    troca = {"srblind": "spdm101", "uvogas": "bdgasfor"}
    jogo = {"tiefling": {"poder SPDM101": 1}, "gnomo": {"poder SPDM101": 1}, "Ogro mago": {"poder BDGASFOR": 1}, "novo": {"poder SPWI101": 1}}
    assert t.nome_da_tabela(jogo, tab, troca) == {"tiefling": {"poder SRBLIND": 1}, "gnomo": {"poder SPDM101": 1}, "Ogro mago": {"poder UVOGAS": 1}, "novo": {"poder SPWI101": 1}}
    assert t.nome_da_tabela(jogo, tab, {}) == jogo
