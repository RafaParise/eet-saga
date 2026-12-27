import palavras_repetidas as P


def test_lista_conserta_e_nao_se_repete():
    for a, b, porque in P.trocas():
        assert a not in b and porque and P.RE.search(a) and not P.RE.search(b), a


def test_sobrou_e_novas():
    l = [["mas não não sabemos", "mas não sabemos", "x"]]
    t = ["", "ela, mas não não sabemos o que é.", "O que que tu quer?", "bem-bem bem", None]
    assert P.sobrou(t, l) == [(1, "mas não não sabemos")]
    assert [i for i, _ in P.novas(t, l)] == [2]
