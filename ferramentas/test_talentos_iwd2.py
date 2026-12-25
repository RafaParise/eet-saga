import talentos_iwd2 as t

TXT = "DODGE: You dodge. Prerequisite: Dex 13+ Benefit: You receive a +1 dodge bonus. Normal: nothing."
LISTA = [(0, "Dodge", TXT), (1, "Iron Will", "IRON WILL: Strong. Benefit: +2 Will.")]


def test_requisito_e_beneficio():
    assert t.requisito(TXT) == "Dex 13+"
    assert t.requisito("X. Prequisite: Dex 13+, base attack bonus +2 or greater Benefit: y") == "Dex 13+, base attack bonus +2 or greater"
    assert t.beneficio(TXT) == "You receive a +1 dodge bonus."
    assert t.requisito(LISTA[1][2]) == ""


def test_erros_acusa_falta_sobra_e_motivo_vazio():
    assert t.erros(LISTA, {"0": ["sim", "x"], "1": ["nao", "y"]}) == []
    assert t.erros(LISTA, {"0": ["sim", "x"], "9": ["sim", "x"]}) == ["sem decisão: 1", "número que não existe: 9"]
    assert t.erros(LISTA, {"0": ["talvez", "x"], "1": ["sim", " "]}) == ["0: destino desconhecido ou sem motivo", "1: destino desconhecido ou sem motivo"]


def test_documento_traz_cada_talento_uma_vez():
    d = t.documento(LISTA, {"notas": {"Medido": ["a"]}, "talentos": {"0": ["sim", "x"], "1": ["nao", "y"]}})
    assert d.count("| Dodge |") == 1 and d.count("| Iron Will |") == 1 and "1 sim" in d and "1 nao" in d
