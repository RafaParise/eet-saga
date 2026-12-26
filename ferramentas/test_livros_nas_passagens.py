from collections import Counter as C

import livros_nas_passagens as n


def test_soma_equipe_e_baus_e_ignora_o_resto():
    save = {"itens": C({"UVLIVR2": 1, "SW1H16": 3}), "baus": {("AR0700.ARE", "x"): ["UVLIVR3", "HELM07"], ("AR0602.ARE", "y"): ["UVLIVR3"]}}
    assert n.livros(save) == (C({2: 1}), C({3: 2}))
    assert n.livros(save, n.ESCOMBROS) == (C({2: 1}), C({3: 1}))


def test_repetido_e_sumido_reprovam():
    certo = {"bg1": (C({2: 1}), C()), "saida": (C({4: 1}), C({2: 1, 3: 1}))}
    assert n.julgar(certo, C({2: 1, 3: 1})) == []
    assert n.julgar({**certo, "saida": (C({4: 1, 2: 1}), C({3: 1, 2: 1}))}, C({3: 1, 2: 1})) == ["saida: 2 livros 2"]
    assert n.julgar({**certo, "saida": (C({2: 1, 3: 1}), C())}, C()) == ["saida: livro BG2 sumiu"]


def test_livro_no_bau_do_palacio_esta_perdido():
    assert n.julgar({"saida": (C({4: 1}), C({2: 1, 3: 1}))}, C({3: 1})) == ["saida: livro BG1 ficou num bau onde nao se volta"]


def test_viagem_e_trono_o_livro_de_antes_volta_e_o_do_destino_vem_junto():
    antes, chega = (C({2: 1}), C()), (C({6: 1}), C({2: 1}))
    assert n.julgar_ida({"antes": antes, "chegada": chega, "volta": (C({6: 1}), C({2: 1}))}, 6, C({2: 1})) == []
    assert n.julgar_ida({"antes": antes, "chegada": chega, "volta": (C({2: 1}), C())}, 6, C()) == ["volta: livro Icewind Dale sumiu"]
    assert n.julgar_ida({"antes": antes, "chegada": chega, "volta": (C({6: 1}), C({2: 1}))}, 6, C()) == ["volta: livro BG1 ficou num bau onde nao se volta"]
    assert n.julgar_ida({"antes": antes, "trono": (C({2: 2, 5: 1}), C())}, 5, C()) == ["trono: 2 livros 2"]


def test_sem_livro_no_comeco_a_prova_nao_vale():
    assert "nada a provar" in n.julgar_ida({"antes": (C(), C()), "trono": (C({5: 1}), C())}, 5, C())[0]


def test_cada_passagem_usa_as_paradas_da_prova_dela():
    import provar_trono
    import provar_viagem
    assert [x for x in n.IDAS["trono"][0]] == [x for x, _ in provar_trono.PARADAS]
    assert n.IDAS["viagem"][0] == n.IDAS["viagem2"][0] == provar_viagem.PARADAS
    assert [n.IDAS[k][2] for k in ("viagem", "viagem2")] == [provar_viagem.ROTAS[s]["de"] + ".ARE" for s in (False, True)]
