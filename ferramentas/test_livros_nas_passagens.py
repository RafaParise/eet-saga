from collections import Counter as C

import livros_nas_passagens as n


def test_soma_equipe_e_baus_e_ignora_o_resto():
    save = {"itens": C({"UVLIVR2": 1, "SW1H16": 3}), "baus": {("AR0700.ARE", "x"): ["UVLIVR3", "HELM07"], ("AR0602.ARE", "y"): ["UVLIVR3"]}}
    assert n.livros(save) == (C({2: 1}), C({3: 2}))


def test_repetido_e_sumido_reprovam():
    certo = {"bg1": (C({2: 1}), C()), "saida": (C({4: 1}), C({2: 1, 3: 1}))}
    assert n.julgar(certo) == []
    assert n.julgar({**certo, "saida": (C({4: 1, 2: 1}), C({3: 1, 2: 1}))}) == ["saida: 2 livros 2"]
    assert n.julgar({**certo, "saida": (C({2: 1, 3: 1}), C())}) == ["saida: sem o livro BG2"]
