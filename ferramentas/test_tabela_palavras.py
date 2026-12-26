import tabela_palavras as t


def s(medio, grande, som="x"):
    return {"medio": medio, "grande": grande, "som": som}


def test_a_formula_vem_de_todas_as_vozes_do_numero():
    jogo = {"CHA_FP07": s("Vita Mortis!", "Vita mortis caio"), "CHA_MM07": s("Vika vortis karem", "*Gunshot*")}
    r = t.do_jogo(jogo)
    assert {x[1] for x in r.values()} == {"Necromancia"}


def test_sem_acordo_e_duvidoso_e_ruido_nao_vira_palavra():
    dele = {"CAS_PM3M": s("[MUSIC PLAYING]", "Tarnie!", "a"), "CHA_MM03": s("[MUSIC PLAYING]", "Tarnie!", "a"), "CAS_PP8M": s("Hadouken", "Hadouken!", "b"), "CAS_M01": s("(air whooshing)", ".", "c")}
    ls = {x[1]: x for x in t.linhas({"jogo": {}, "dele": dele})}
    assert ls["CAS_PM3M = CHA_MM03"][4] == "ouvir"
    assert ls["CAS_PP8M"][4] == "Provável"
    assert ls["CAS_M01"][2].startswith("sem fala")
