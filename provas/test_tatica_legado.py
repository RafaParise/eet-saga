import tatica_legado as tl


def test_as_magias_cabem_nas_vagas_e_protecao_vem_antes_do_dano():
    vagas = {"1": "4", "2": "4", "3": "4", "4": "3", "5": "3", "6": "0", "7": "0"}
    m = tl.magias_do_mago(vagas)
    for c in range(1, 8):
        assert sum(n for x, _, n in m if x[4] == str(c)) == int(vagas[str(c)])
    quando = [q for _, q, _ in m]
    assert quando.index("pele") < quando.index("espelho") < quando.index("bicho") < quando.index("dano")


def test_circulo_seis_reparte_entre_escudo_e_ajuda():
    assert [(m, n) for m, _, n in tl.magias_do_mago({"6": "5"})] == [("SPWI611", 4), ("SPWI613", 1)]


def test_protecao_so_se_gasta_quando_acabou():
    r = tl.roteiro_mago([("SPWI408", "pele", 3), ("SPWI212", "espelho", 4), ("SPWI501", "bicho", 2)])
    assert "CheckStat(Myself,0,STONESKINS)" in r and "!StateCheck(Myself,STATE_MIRRORIMAGE)" in r and "NumCreatureLT([ALLY],4)" in r
    assert r.index("SPWI408") < r.index("SPWI212") < r.index("SPWI501") < r.index("AttackReevaluate")


def test_ajuda_vai_uma_vez_a_cada_um_que_bate():
    r = tl.roteiro_mago([("SPWI613", "ajuda", 3)])
    assert [f'ForceSpellRES("SPWI613",Player{p})' in r for p in (1, 2, 3, 4, 5)] == [False, True, True, True, False]


def test_recuo_tem_descanso_e_so_com_pocao():
    r = tl.recua(["POTN52"])
    assert "UVCORRE" in r and 'HasItem("POTN52",Myself)' in r and "RunAwayFrom" in r


def test_magos_ficam_entre_o_inimigo_e_quem_bate():
    v = tl.LUGARES((1155, 700), (1155, 860))
    assert len(v) == 6 and min(x for x, _ in v[4:]) > max(x for x, _ in v[1:4])


def test_sem_esqueleto_sobrando_nao_ha_bloco():
    assert tl.esqueletos_na_luta("SPPR301", 0) == "" and "SPPR301" in tl.esqueletos_na_luta("SPPR301", 1)
