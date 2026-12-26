import concordancia as c

BASE = ["Pegue a arma. Usou uma arma; o fio da arma, na arma, esta arma."] * 10 + ["Viu o templo, um templo, do templo, no templo."] * 10


def test_aprende_do_proprio_texto_e_acusa_a_minoria():
    g = c.generos(BASE)
    assert g["arma"] == "fs" and g["templo"] == "ms"
    assert [x[0] for x in c.erros([(1, "Achou um arma."), (2, "Achou uma arma."), (3, "Foi pela templo.")], g)] == [1, 3]


def test_pronome_e_nome_proprio_nao_acusam():
    g = c.generos(BASE)
    assert c.erros([(1, "Ele os arma bem."), (2, "O guarda do Arma")], g) == []
