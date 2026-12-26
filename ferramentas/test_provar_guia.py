import provar_guia as g


def log(sem="", andam=2):
    linhas = []
    for nome, a, _ in g.MISSOES:
        linhas += [f"UVREF {a} por descobrir lugar 7 [X] 0 em curso, 3 por descobrir, 0 feitas", f"UVREF {a} parte andam {andam}"]
        linhas += [f"UVREF {a} {e} estado {i} linha 1 de 3: {nome}" for i, e in enumerate(g.ESTADOS) if e != sem]
    return "\n".join(linhas)


ANDAM = {a: 2 for _, a, _ in g.MISSOES}


def test_passa_e_reprova_por_estado():
    assert g.comparar(log(), ANDAM) == []
    assert len(g.comparar(log(sem="feita"), ANDAM)) == len(g.MISSOES)


def test_grupo_da_equipe_tem_de_aparecer_inteiro():
    assert len(g.comparar(log(andam=1), ANDAM)) == len(g.MISSOES)
    assert g.comparar(log(andam=0), dict.fromkeys(ANDAM, 0))


def test_conta_o_grupo_do_guia():
    lua = "uvGuiaEquipe = {\n  {jogo = 'BG1', nome = 0, andam = true, {5, 0}, {6, 9}, {5, 1}},\n}\n"
    assert g.equipe_do_guia(lua, {"BG4500": "BG1", "AR0700": "BG2"}) == {"BG4500": 2, "AR0700": 0}


def test_cada_missao_passa_pelos_tres_estados():
    fs = [x for _, _, x in g.fases([(1, 11), (2, 22)])]
    assert sum("uvDiz" in x for x in fs) == 8 and fs[-1] == "uvLog('fim')"
