"""provar_dragonspear_convidados: a comparacao e a ordem da partida, sem abrir o jogo"""
import copy
from collections import Counter

import provar_dragonspear_convidados as m

A = {"equipe": {k: "BG2600" for k in range(6)}, "MINSC": [(False, Counter(SW2H11=1, POTN45=2))], "CORAN": [(True, Counter())], "chao": Counter()}
D = {"equipe": {k: "BD0103" for k in range(6)}, "MINSC": [], "CORAN": [], "chao": Counter(SW2H11=1, POTN45=2, BOOT01=5)}


def com(**k):
    d = copy.deepcopy(D)
    d.update(k)
    return m.comparar(A, d)


def test_tudo_no_bau():
    assert com() == []


def test_item_perdido_equipe_faltando_ou_convidado_que_ficou_reprova():
    assert "POTN45" in com(chao=Counter(SW2H11=1, POTN45=1))[0]
    assert com(equipe={0: "BD0103"}) and com(MINSC=A["MINSC"])


def test_cena_que_nao_rodou_e_sem_prova():
    assert com(equipe=A["equipe"])[0].startswith("SEM PROVA")


def test_a_cena_e_a_do_jogo_e_vem_depois_da_morte():
    fs = [x[2] for x in m.fases()]
    onde = lambda q: next(i for i, x in enumerate(fs) if q in x)  # noqa: E731
    assert onde("Kill(") < onde("SaveGame") < onde("BDSODTRN") and not any("K#TELBGT" in x for x in fs)


def test_o_que_nao_se_larga_vai_com_o_dono():
    a = copy.deepcopy(A)
    a["MINSC"][0][1]["MISC84"] = 1
    assert "MISC84" in m.comparar(a, D)[0] and m.comparar(a, D, {"MISC84"}) == []
    assert m.comparar(a, {**D, "chao": Counter(SW2H11=1)}, {"MISC84"})
