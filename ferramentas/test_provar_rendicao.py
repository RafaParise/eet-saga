import provar_rendicao as g


def test_julga():
    inteiro = ["chegou 0", "rende", "conversa 6", "conversa 10", "conversa 12", "depois 13", "fim"]
    assert g.julgar(inteiro, "revelado")[0] == 0
    assert g.julgar([x for x in inteiro if x != "conversa 12"], "anonimo")[0] == 0
    assert g.julgar([x for x in inteiro if x != "conversa 12"], "revelado")[0] == 2  # nao passou pela cena que congela
    assert g.julgar(inteiro[:5], "revelado")[0] == 1  # congelou no meio
    assert g.julgar(["chegou 0", "rende", "conversa 10", "depois 11", "fim"], "anonimo")[0] == 1
    assert g.julgar(["chegou 0", "rende", "depois 6", "fim"], "anonimo")[0] == 2


def test_a_cena_comeca_pelo_valor_que_o_khalid_poe():
    fs = g.fases(1)
    assert any('SetGlobal("bd_bridgefort_plot","GLOBAL",6)' in x for _, x in fs) and "uvPrimeira = 1" in fs[0][1]
