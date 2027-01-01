from collections import Counter as C

import provar_lista_vazia as t

TEM = C({i: 1 for i in t.ITENS})


def test_diz_qual_passo_tirou():
    assert t.julgar({n: TEM for n, _ in t.PASSOS}) == (False, [])
    tirou = {"antes": TEM, "nada": TEM, "vazia": TEM, "fragil": C()}
    sem, ruim = t.julgar(tirou, ["id0000"])
    assert not sem and len(ruim) == 1 and ruim[0].startswith("fragil: tirou")
    assert t.julgar(tirou) == (False, [])  # ninguem chama: o comando existe no motor e nao age no jogo
    assert t.julgar({"antes": TEM, "nada": TEM, "vazia": C(), "fragil": C()})[1][0].startswith("vazia: tirou")


def test_acha_quem_ainda_chama():
    tem, nao = b"RE\n100AC\n280OB\n0 0 OB\n", b"RE\n100AC\n30OB\n1280 0 OB\n"
    assert t.chamam(lambda n, _: tem if n == "iw0000" else nao) == ["iw0000"]


def test_sem_item_ou_sem_save_nao_e_prova():
    assert t.julgar({n: C() for n, _ in t.PASSOS})[0] and t.julgar({"antes": TEM})[0]


def test_so_a_lista_vazia_difere_do_controle():
    assert t.LISTAS["uvlnada"].startswith(t.LISTAS["uvlvazi"]) and t.LISTAS["uvlnada"] != t.LISTAS["uvlvazi"]
