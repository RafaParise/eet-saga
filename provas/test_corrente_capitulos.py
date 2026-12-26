import corrente_capitulos as c

BAF = '''IF
  Global("Chapter","GLOBAL",2)
  Dead("Mulahey")  // nome
  OR(2)
    PartyHasItem("SCRL2V")
    Global("LEU","GLOBAL",1)
  !Dead("Khalid")
THEN
  RESPONSE #100
    IncrementChapter("Chptxt3")
END
'''


def test_blocos_e_o_que_pedem():
    (cond, acoes), = c.blocos(BAF)
    assert len(cond) == 6 and c.VIRA.search(acoes)[1] == "Chptxt3"
    assert c.pede(cond) == [[("morto", "mulahey")], [("item", "scrl2v"), ("variavel", "leu")]]


def test_falta_so_quando_nenhuma_alternativa_serve():
    g = c.pede(c.blocos(BAF)[0][0])
    assert c.confere(g, lambda t, n: n in ("mulahey", "leu")) == []
    assert c.confere(g, lambda t, n: n == "scrl2v") == ["morto mulahey"]
    assert c.confere(g, lambda t, n: n == "mulahey") == ["item scrl2v ou variavel leu"]


def test_ou_com_condicao_livre_nao_trava():
    assert c.confere(c.pede(["OR(2)", 'PartyHasItem("X")', "True()"]), lambda *_: False) == []


def test_valor_zero_e_capitulo_nao_pedem_nada():
    assert c.um('Global("A","GLOBAL",0)') is None and c.um('GlobalGT("A","GLOBAL",0)') == ("variavel", "a") and c.um('Global("Chapter","GLOBAL",5)') is None
