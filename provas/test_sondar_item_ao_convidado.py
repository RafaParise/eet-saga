"""o juiz do sondar_item_ao_convidado.py: copia, falta e troca de dono aparecem; controle quebrado nunca vira resultado"""
import copy

import pytest
import sondar_item_ao_convidado as s


def save():
    leva = {"Player1": ["STAF01"], "MINSC": [], "FAMFAIR": []}
    for i, (_, quem, _) in s.TODOS.items():
        for q in (quem,) if isinstance(quem, str) else quem:
            leva[q].append(i)
    return {"equipe": {"Player1": {"itens": leva["Player1"]}}, "fora": {"Minsc": {"ea": 3, "itens": leva["MINSC"]}, "Dynaheir": {"ea": 128, "itens": []}, "famfair": {"ea": 3, "itens": leva["FAMFAIR"]}}}


def test_cada_um_com_o_seu():
    assert s.julgar(save())[1] == 0


@pytest.mark.parametrize("estraga", [
    lambda x: x["equipe"]["Player1"]["itens"].append("BOOT01"),  # copia
    lambda x: x["fora"]["Minsc"]["itens"].remove("BOOT01"),  # ninguem
    lambda x: x["fora"]["Minsc"]["itens"].append("RING02"),  # dois
    lambda x: (x["fora"]["Minsc"]["itens"].remove("AMUL02"), x["fora"]["Dynaheir"]["itens"].append("AMUL02")),  # nao passou
    lambda x: x["equipe"]["Player1"]["itens"].remove("BOOT04"),  # o conserto tirou a copia do familiar de verdade
])
def test_defeito_aparece(estraga):
    x = copy.deepcopy(save())
    estraga(x)
    assert s.julgar(x)[1] == 1


@pytest.mark.parametrize("estraga", [
    lambda x: x["equipe"]["Player1"]["itens"].remove("HELM02"),
    lambda x: x["fora"]["Minsc"]["itens"].remove("BELT02"),
    lambda x: x["fora"]["Minsc"].update(ea=2),
    lambda x: x["fora"]["famfair"].update(ea=4),
])
def test_sem_controle_nao_e_prova(estraga):
    x = copy.deepcopy(save())
    estraga(x)
    assert s.julgar(x)[1] == 2


def test_so_o_minsc_entra_na_lista_por_acao():
    acoes = [a for _, a in s.cena(lambda a: a)]
    assert sum("AddFamiliar()" in a for a in acoes) == 1 and not any("DYNAHEIR" in a and "AddFamiliar" in a.split("DYNAHEIR")[1][:30] for a in acoes)
