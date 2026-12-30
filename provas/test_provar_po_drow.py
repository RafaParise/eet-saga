"""o juiz do provar_po_drow.py: aprova so quando cada item drow do convidado virou um po, e sem medida nunca e aprovado"""
import copy

import pytest
import provar_po_drow as p

ITENS = ["DWBOLT01", "DWCLCK01", "DWPLAT01", "DWSW1H01", "DWXBOW01", "MISC9W"]


def saves():
    de = p.reparte(ITENS)
    fora = lambda q, tem, area: {"area": area, "ea": 3, "itens": tem + ([p.BOLSA[q][0]] if q in p.BOLSA else [])}  # noqa: E731
    a = {"equipe": {"Player1": {"area": "BG2600", "itens": ["CLUB01", p.SOLTO, "UVBOLS1"]}}, "fora": {q.title(): fora(q, list(x), "BG2600") for q, x in de.items()}, "globais": {}}
    d = {"equipe": {"Player1": {"area": p.CHEGA, "itens": ["CLUB01", p.PO, "UVBOLS1"]}}, "fora": {q.title(): fora(q, [p.PO] * len(x), p.CHEGA) for q, x in de.items()},
         "globais": {"drowitemcheckdone": 1, "uvqb2": 1, "uvqb3": 1}}
    return a, d


def test_tudo_virou_po():
    linhas, saida = p.julgar(ITENS, *saves(), {})
    assert saida == 0 and any('HasItem("MISC9W",Player1) diz NAO' in x and 'PartyHasItem("MISC9W") diz SIM' in x for x in linhas)


def test_como_hoje_reprova():
    a, d = saves()
    for q in d["fora"]:
        d["fora"][q]["itens"] = list(a["fora"][q]["itens"])
    assert p.julgar(ITENS, a, d, {})[1] == 1


@pytest.mark.parametrize("estraga", [
    lambda a, d: d["fora"]["Dynaheir"]["itens"].append(p.PO),  # po a mais
    lambda a, d: d["fora"]["Minsc"]["itens"].append("DWBOLT01"),  # sobrou um
    lambda a, d: d["equipe"]["Player1"]["itens"].append(p.SOLTO),  # a troca da equipe quebrou
])
def test_defeito_reprova(estraga):
    a, d = map(copy.deepcopy, saves())
    estraga(a, d)
    assert p.julgar(ITENS, a, d, {})[1] == 1


@pytest.mark.parametrize("estraga", [
    lambda a, d: a["fora"]["Minsc"]["itens"].remove("DWBOLT01"),
    lambda a, d: d["fora"].pop("Dynaheir"),
    lambda a, d: d["fora"]["Minsc"].update(ea=2),
    lambda a, d: d["fora"]["Minsc"].update(area="BG2600"),
    lambda a, d: d["equipe"]["Player1"].update(area="BG2600"),
    lambda a, d: d["globais"].pop("drowitemcheckdone"),
])
def test_sem_prova(estraga):
    a, d = map(copy.deepcopy, saves())
    estraga(a, d)
    assert p.julgar(ITENS, a, d, {})[1] == 2


def test_bolsa_sem_controle_nao_e_medida():
    a, d = saves()
    d["globais"].pop("uvqb2")
    assert any(x.startswith("SEM MEDIDA da bolsa") for x in p.julgar(ITENS, a, d, {})[0])


def test_todo_item_vai_a_alguem_uma_vez():
    de = p.reparte(ITENS)
    assert sorted(de["MINSC"] + de["DYNAHEIR"]) == ITENS and "DWCLCK01" in de["DYNAHEIR"]
