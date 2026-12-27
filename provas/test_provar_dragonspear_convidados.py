"""provar_dragonspear_convidados: a comparacao e a ordem da partida, sem abrir o jogo"""
import copy

import provar_dragonspear_convidados as m

A = {"equipe": {k: "BG2600" for k in range(6)}, "MINSC": [("BG2600", 3, False, False)], "CORAN": [("BG2600", 3, True, True)]}
D = {"equipe": {k: "BD0103" for k in range(6)}, "MINSC": [("BD0103", 3, False, False)], "CORAN": [("BD0103", 3, True, True)]}


def com(**k):
    d = copy.deepcopy(D)
    d.update(k)
    return m.comparar(A, d)


def test_todos_chegam():
    assert com() == []


def test_convidado_deixado_para_tras_reprova():
    assert com(MINSC=[("BG2600", 3, False, False)]) and com(CORAN=[])


def test_repetido_ressuscitado_ou_sem_item_reprova():
    assert com(MINSC=D["MINSC"] * 2) and com(CORAN=[("BD0103", 3, False, True)]) and com(CORAN=[("BD0103", 3, True, False)])


def test_cena_que_nao_rodou_e_sem_prova():
    assert com(equipe=A["equipe"])[0].startswith("SEM PROVA")


def test_a_cena_e_a_do_jogo_e_vem_depois_da_morte():
    fs = [x[2] for x in m.fases()]
    onde = lambda q: next(i for i, x in enumerate(fs) if q in x)  # noqa: E731
    assert onde("Kill(") < onde("SaveGame") < onde("BDSODTRN") and not any("K#TELBGT" in x for x in fs)
