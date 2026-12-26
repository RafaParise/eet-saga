import gatilhos_chefes as g

TRIG = {1: "dead", 0x25: "die", 3: "global", 4: "globalgt"}
ACT = {10: "startcutscene", 11: "setglobal", 12: "createcreature"}


def test_morte_direta_do_proprio_e_por_variavel_de_sprite():
    b = g.bloco(['1 0 0 0 0 "Sarevok" ""', '37 0 0 0 0 "" ""', '3 0 0 0 0 "GLOBALSPRITE_IS_DEADvivo" ""', '4 0 0 0 0 "GLOBALSPRITE_IS_DEADmorto" ""', '1 0 1 0 0 "Nao" ""'], [], TRIG, ACT)
    assert b["mortes"] == ["sarevok", g.PROPRIO, "!vivo", "morto", "!nao"]


def test_o_que_o_bloco_faz():
    b = g.bloco([], ['10OB0 0 "cut1" ""', '11OB3 0 0 "GLOBALchapter" ""', '12OB0 0 "ogre01" ""'], TRIG, ACT)
    assert b["faz"][0] == ("startcutscene", "cut1") and b["faz"][1][0] == "chapter" and b["cria"] == ["ogre01"]


def test_defeitos():
    gat = [{"roteiro": "r", "mortes": ["x", g.PROPRIO, "!y"], "faz": [("startcutscene", "nada")]}]
    d = g.defeitos(gat, {}, {"y": {"yy"}}, {}, set(), {"outra"})
    assert d == [("NINGUEM", "r", "x"), ("SEM CENA", "r", "nada"), ("SEM LUGAR", "r", "y")]


def test_jogo_da_cena_vem_de_quem_chama():
    gat = [{"roteiro": "ar1515", "faz": [("startcutscene", "cena")]}, {"roteiro": "cena", "faz": []}, {"roteiro": "solto", "faz": []}]
    g.dar_jogo(gat, {}, {}, {}, {"IWD": {"solto"}})
    assert [x["jogo"] for x in gat] == ["BG2", "BG2", "IWD"]


def test_guarda_quantas_mortes_o_roteiro_pede():
    """26/12: NumDead("udumb02",3) virava so "udumb02 morreu", a prova punha 1 e dois gatilhos de ar2400 ficavam como se nao disparassem"""
    b = g.bloco(['5 3 0 0 0 "Udumb02" ""', '6 5 1 0 0 "Udumb02" ""', '1 0 0 0 0 "Sarevok" ""', '4 2 0 0 0 "GLOBALSPRITE_IS_DEADvivo" ""'], [], {1: "dead", 4: "globalgt", 5: "numdead", 6: "numdeadgt"}, {})
    assert b["mortes"] == ["udumb02", "!udumb02", "sarevok", "vivo"]
    assert b["quantas"] == [("global", 3), ("globalgt", 5), None, ("globalgt", 2)]
