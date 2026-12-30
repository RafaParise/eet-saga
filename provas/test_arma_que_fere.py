import arma_que_fere as a

CLAVA3 = {"enc": 3, "flags": a.MAGICA, "tipos": {"esm"}}
COMUM = {"enc": 0, "flags": 0, "tipos": {"corte"}}


def alvo(imune=(), **res):
    return {"imune": list(imune), "res": res}


def test_imunidade_a_arma_por_encanto_e_por_ser_comum():
    assert a.fere(CLAVA3, alvo([(0, 2), (2, 0)])) and not a.fere(CLAVA3, alvo([(0, 3)])) and not a.fere(COMUM, alvo([(2, 0)])) and not a.fere(CLAVA3, alvo([(1, 0)]))


def test_prata_ferro_frio_e_duas_maos():
    prata, duas = {**COMUM, "flags": a.PRATA}, {**CLAVA3, "flags": a.MAGICA | a.DUAS}
    assert a.fere(prata, alvo([(5, 0)])) and not a.fere(COMUM, alvo([(5, 0)])) and a.fere(CLAVA3, alvo([(5, 0)]))
    assert not a.fere(duas, alvo([(6, 0)])) and a.fere(CLAVA3, alvo([(6, 0)])) and a.fere({**COMUM, "flags": a.FERRO}, alvo([(11, 0)])) and not a.fere(COMUM, alvo([(11, 0)]))


def test_resistencia_de_100_so_cai_com_outro_tipo_ou_elemento():
    golem = alvo(corte=100, perf=100, fogo=50)
    assert not a.fere(COMUM, golem) and a.fere(CLAVA3, golem) and a.fere({**COMUM, "tipos": {"corte", "fogo"}}, golem) and a.fere(COMUM, alvo(corte=99))


def test_pericia_pela_tabela_da_classe():
    t = "2DA V1.0\n0\nID NAME_REF DESC_REF MAGE FIGHTER THIEF\nBASTARDSWORD 89 1 2 0 5 0\nDAGGER 96 1 2 1 5 1\nEXTRA2 3 0 0 0 0 0\n"
    r = a.treina(t)
    assert r["guerreiro"] == {89, 96} and r["mago"] == {96} == r["ladrao"] and r["monge"] == set()


def test_obrigatorio_junta_a_morte_direta_e_a_por_variavel():
    assert a.obrigatorios([{"mortes": ["Sarevok"], "por_variavel": []}, {"mortes": [], "por_variavel": ["yaga"]}]) == {"sarevok", "yaga"}
