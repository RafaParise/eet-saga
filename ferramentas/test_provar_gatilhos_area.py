import provar_gatilhos_area as g


def gat(vars_=(), mortes=()):
    return {"vars": list(vars_), "mortes": list(mortes)}


def test_acha_o_valor_que_serve_a_todas_as_condicoes():
    assert g.valor([(False, "globalgt", 3), (False, "globallt", 6), (True, "global", 4)]) == 5
    assert g.valor([(False, "global", 1), (False, "global", 2)]) is None
    assert g.valor([(False, "globaltimernotexpired", 0)]) == g.LONGE and 0 < g.valor([(False, "globaltimerexpired", 0)]) < 100


def test_preparo_liga_variavel_de_area_e_a_morte():
    p, m = g.preparo(gat(["global(Abriu,MYAREA,1)", "!global(X,GLOBAL,0)"], ["trgeni01", "!yxun"]), "ar0100")
    assert m == "" and p["ABRIU", "AR0100"] == 1 and p["X", "GLOBAL"] != 0 and p["SPRITE_IS_DEADTRGENI01", "GLOBAL"] > 0 and p["SPRITE_IS_DEADYXUN", "GLOBAL"] <= 0


def test_diz_por_que_nao_da():
    assert "LOCALS" in g.preparo(gat(["global(a,LOCALS,1)"]), "ar0100")[1]
    assert g.preparo(gat(["global(a,GLOBAL,1)", "global(a,GLOBAL,2)"]), "ar0100")[1].startswith("IMPOSSIVEL")
