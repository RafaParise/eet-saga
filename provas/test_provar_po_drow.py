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
         "globais": {"uvqb2": 1, "uvqb3": 1}}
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
    lambda a, d: d["equipe"]["Player1"].update(itens=list(a["equipe"]["Player1"]["itens"])),  # o roteiro nao rodou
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


def test_protagonista_com_item_dos_convidados_nao_e_prova():
    a, d = saves()
    a["equipe"]["Player1"]["itens"].append("DWPLAT01")
    linhas, saida = p.julgar(ITENS, a, d, {})
    assert saida == 2 and "DWPLAT01" in linhas[0]


def test_tira_a_pausa_do_capitulo_antes_de_salvar():
    acoes = [x for _, x in p.cena(lambda a: a, ITENS)]
    vai = next(i for i, x in enumerate(acoes) if "MoveToArea" in x)
    salva = next(i for i, x in enumerate(acoes) if i > vai and "SaveGame" in x)
    assert vai < acoes.index(p.ANDA) < salva


def do_trono():
    itens = [i for i in ITENS if i != "MISC9W"]
    a, d = saves()
    for q, x in p.reparte(itens).items():
        a["fora"][q.title()]["itens"] = list(x) + ([p.BOLSA[q][0]] if q in p.BOLSA else [])
        d["fora"][q.title()].update(area=p.TRONO, itens=[p.PO] * len(x))
    d["equipe"]["Player1"].update(area=p.TRONO, itens=list(a["equipe"]["Player1"]["itens"]))
    a["globais"], d["globais"] = {p.SEGURO: 1}, {p.SEGURO: 0}
    return itens, a, d


def test_trono_julga_so_os_convidados():
    itens, a, d = do_trono()
    assert p.julgar(itens, a, d, {}, True)[1] == 0
    d["fora"]["Minsc"]["itens"] = list(a["fora"]["Minsc"]["itens"])
    assert p.julgar(itens, a, d, {}, True)[1] == 1


def test_trono_sem_a_marca_mudar_nao_e_prova():
    itens, a, d = do_trono()
    d["globais"][p.SEGURO] = 1
    assert p.julgar(itens, a, d, {}, True)[1] == 2


def test_trono_sai_do_enclave_com_a_marca_em_1():
    acoes = [x for _, x in p.cena(lambda a: a, ITENS, True)]
    assert any(f'SetGlobal("{p.SEGURO}","GLOBAL",1)' in x for x in acoes) and any(p.TRONO in x for x in acoes) and not any(p.CHEGA in x for x in acoes)
