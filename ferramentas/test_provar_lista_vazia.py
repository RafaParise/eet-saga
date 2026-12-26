from collections import Counter as C

import provar_lista_vazia as t

TEM = C({i: 1 for i in t.ITENS})


def test_diz_qual_passo_tirou():
    assert t.julgar({n: TEM for n, _ in t.PASSOS}) == (False, [])
    sem, ruim = t.julgar({"antes": TEM, "nada": TEM, "vazia": TEM, "fragil": C()})
    assert not sem and len(ruim) == 1 and ruim[0].startswith("fragil: tirou")


def test_sem_item_ou_sem_save_nao_e_prova():
    assert t.julgar({n: C() for n, _ in t.PASSOS})[0] and t.julgar({"antes": TEM})[0]


def test_so_a_lista_vazia_difere_do_controle():
    assert t.LISTAS["uvlnada"].startswith(t.LISTAS["uvlvazi"]) and t.LISTAS["uvlnada"] != t.LISTAS["uvlvazi"]
