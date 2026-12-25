import catalogo_aparencias as c


def test_motivos():
    lista = {"CHMB": "Guerreiro humano"}
    assert c.motivo("CHMB", ["CHMB1INV"], lista, None)[0] == "repetida"
    assert c.motivo("XHFF", ["XHFF1INV"], lista, "Guerreira humana")[0] == "repetida"
    assert c.motivo("MSKL", ["MSKL1G1"], lista, None)[0] == "criatura"
    assert c.motivo("CMNK", ["CMNK1G1", "CMNK1INV"], lista, None)[0] == "FALTA"


def test_md_conta_e_poe_a_falta_no_alto():
    t = c.md([(1, "A", "X", "na lista", "Mago"), (2, "B", "Y", "FALTA", "z")], c.Counter(monster=3), "jogo")
    assert "1 na janela" in t and "1 que faltam" in t and t.index("0x0002") < t.index("0x0001")
