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
    assert "CheckStat(Myself,0,STONESKINS)" in r and "!StateCheck(Myself,STATE_MIRRORIMAGE)" in r and f"NumCreatureLT([ALLY],{tl.QUANTOS_BICHOS})" in r
    assert r.index("SPWI408") < r.index("SPWI212") < r.index("SPWI501")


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


def test_a_arma_do_matador_pede_protecao_antes_do_manto():
    quando = [q for _, q, _ in tl.magias_do_mago({"6": "2", "8": "2", "9": "1"})]
    assert quando.index("imune") < quando.index("arma") < quando.index("manto")


def test_invocar_tem_descanso_e_com_os_magos_atras_o_bicho_nasce_la_na_frente():
    m = [("SPWI309", "bicho", 2), ("SPWI716", "bicho", 1)]
    perto, longe = tl.roteiro_mago(m), tl.roteiro_mago(m, atras=(1215, 700))
    assert perto.count('SetGlobalTimer("UVBICHO"') == 2 and 'ForceSpellRES("SPWI309",Myself)' in perto
    assert 'ForceSpellPointRES("SPWI309",[1215.700])' in longe and 'ForceSpellRES("SPWI716",Myself)' in longe


def test_magos_atras_nao_mudam_o_lugar_de_quem_bate():
    a, b = tl.LUGARES((1155, 700), (1155, 860)), tl.ATRAS_TODOS((1155, 700), (1155, 860))
    assert a[:4] == b[:4] and {y for _, y in b[4:]} == {860} and len(set(b)) == 6


def test_reencontro_so_depois_de_ter_visto_e_o_clerigo_traz_o_chefe():
    r = tl.reencontro((1, 2), ("balth",), (3, 4))
    assert "Continue()" in r and 'GlobalTimerExpired("UVVISTO","LOCALS")' in r and 'ActionOverride("balth",JumpToPoint([3.4]))' in r and "JumpToPoint([1.2])" in r


def test_vara_so_em_quem_ainda_se_mexe():
    r = tl.varas(("SEMAJ", "Tazok"))
    assert r.count("STATE_HELPLESS") == 2 and 'UseItem("WAND04","Tazok")' in r and "NumCreatureLT" in r


def test_cada_um_leva_o_nome_do_papel():
    g = bytearray(0x28 + 352 * 2)
    g[0x20:0x28] = (0x28).to_bytes(4, "little") + (2).to_bytes(4, "little")
    b = tl.batiza(g)
    assert b[0x28 + 0xC0:].startswith(b"Clerigo\0") and b[0x28 + 352 + 0xC0:].startswith(b"Guerreiro\0") and len(b) == len(g)


def test_mago_nunca_bate_para_nao_tomar_o_lugar_de_quem_fere():
    m = [("SPWI112", "dano", 1)]
    assert "Attack" not in tl.roteiro_mago(m) and "Attack" not in tl.roteiro_mago(m, atras=(1, 2))


def test_coragem_volta_a_quem_entrou_em_panico_e_so_enquanto_houver():
    r = tl.coragem(2)
    assert r.count("STATE_PANIC") == 6 and 'GlobalLT("UVCORAGEM","LOCALS",2)' in r and 'ForceSpellRES("SPPR108",Player4)' in r
    assert tl.coragem(0) == ""


def test_teto_de_invocados_vale_para_mago_vara_e_clerigo():
    antes = tl.QUANTOS_BICHOS
    try:
        tl.com_invocados(2)
        for r in (tl.roteiro_mago([("SPWI501", "bicho", 1)]), tl.varas(()), tl.esqueletos_na_luta("SPPR301", 1)):
            assert "NumCreatureLT([ALLY],2)" in r and f"NumCreatureLT([ALLY],{antes})" not in r
    finally:
        tl.com_invocados(antes)
    assert f"NumCreatureLT([ALLY],{antes})" in tl.roteiro_mago([("SPWI501", "bicho", 1)])


def test_revela_so_com_alvo_invisivel_e_ate_acabar_a_vaga():
    r = tl.revela(("BDBELHIF",), 2)
    assert 'StateCheck("BDBELHIF",STATE_IMPROVEDINVISIBILITY)' in r and 'GlobalLT("UVREVELA","LOCALS",2)' in r and "SPPR505" in r
    assert tl.revela(("BDBELHIF",), 0) == ""


def test_revela_espera_a_dissipacao_do_inimigo():
    """Sarevok, 31/12: o Semaj nasce invisivel, a unica Visao saia ali, e o Remover Magia dele, aos 8 s, a levava: 0 Brechas em cinco lutas"""
    r = tl.revela(("SEMAJ",), 1, depois=12)
    marca, lanca = r.split("SPPR505")[0].split("END\n", 1)
    assert "See(NearestEnemyOf(Myself))" in marca and 'SetGlobalTimer("UVREVELAR","LOCALS",12)' in marca and "Continue()" in marca
    assert 'Global("UVREVIU","LOCALS",1)' in lanca and '!GlobalTimerNotExpired("UVREVELAR","LOCALS")' in lanca
    assert "UVREVIU" not in tl.revela(("BDBELHIF",), 2)
    assert 'SetGlobal("UVREVELOU","GLOBAL",1)' in r  # o motor escreve a global no diario: da para ver a hora em que saiu


def test_o_protagonista_se_esconde_e_sai_de_perto():
    r = tl.some(3)
    assert 'GlobalLT("UVSANTO","LOCALS",3)' in r and "SPPR109" in r and "RunAwayFrom" in r and r.count("CheckStat(Myself,0,SANCTUARY)") == 2
    assert tl.some(0) == ""


def test_o_protagonista_fica_fora_do_raio_em_que_o_chefe_o_escolhe():
    r = tl.longe(("balth",))
    assert 'Range("balth",22)' in r and 'RunAwayFrom("balth",30)' in r and tl.longe(()) == ""


def test_brecha_so_com_a_protecao_de_pe_e_um_mago_de_cada_vez():
    plano = {**tl.PLANO, **tl.COM_BRECHA}
    m = tl.magias_do_mago({"5": 5}, plano)
    assert m == [("SPWI513", "brecha", 3), ("SPWI501", "bicho", 2)]
    r = tl.roteiro_mago(m, ("hellslay",))
    assert 'ForceSpellRES("SPWI513","hellslay")' in r and "PROTECTION_FROM_MAGICAL_WEAPONS" in r and 'SetGlobalTimer("UVBRECHA","GLOBAL",3)' in r
    assert r.index("SPWI513") < r.index("SPWI501") and "SPWI513" not in tl.roteiro_mago(tl.magias_do_mago({"5": 5}), ("hellslay",))


def test_remover_magia_nao_espera_enxergar_o_mago_e_so_sai_com_a_opcao():
    m = tl.magias_do_mago({"3": 4}, {**tl.PLANO, **tl.COM_LIMPA})
    assert m == [("SPWI326", "limpa", 2), ("SPWI309", "bicho", 2)]
    r = tl.roteiro_mago(m, ("Tazok", "SEMAJ"), limpa=("SEMAJ",))
    assert 'ForceSpellRES("SPWI326","SEMAJ")' in r and 'See("SEMAJ")' not in r and 'ForceSpellRES("SPWI326","Tazok")' not in r
    assert "STATE_IMPROVEDINVISIBILITY" in r and 'SetGlobalTimer("UVLIMPA","GLOBAL",3)' in r and r.index("SPWI326") < r.index("SPWI309")
    assert "SPWI326" not in tl.roteiro_mago(tl.magias_do_mago({"3": 4}), ("SEMAJ",))


def test_epico_so_gasta_o_que_tem_e_o_furacao_espera_chegar_perto():
    assert tl.epico(0, 0, 0) == ""
    r = tl.epico(2, 1, 2, ("balth",))
    assert r.count("ForceSpellRES") == 3 and 'GlobalLT("UVSPCL901","LOCALS",2)' in r and r.count('Range("balth",5)') == 2
    assert "SPCL900" not in tl.epico(1, 0, 0)


def test_so_um_planetario_de_cada_vez():
    ms = tl.magias_do_mago({"9": 3}, {**tl.PLANO, **tl.COM_EPICA})
    assert ("SPWI923", "astro", 1) in ms and ("SPWI907", "imune", 2) in ms
    assert '"UVASTRO","GLOBAL",140' in tl.roteiro_mago(ms)


def test_a_armadura_de_fe_so_se_repete_quando_acaba():
    assert tl.fe(0) == "" and '!GlobalTimerNotExpired("UVFEDURA","LOCALS")' in tl.fe(2) and 'GlobalLT("UVFE","LOCALS",2)' in tl.fe(2)


def test_mago_com_brecha_guarda_a_vez_enquanto_a_visao_sai():
    """31/12: a vez saia num Projetil Magico 2 s antes de o Semaj aparecer, e a Brecha nunca foi lancada"""
    m = [("SPWI408", "pele", 1), ("SPWI513", "brecha", 2), ("SPWI312", "abre", 1), ("SPWI309", "bicho", 1), ("SPWI112", "dano", 4)]
    blocos = {q: [b for b in tl.roteiro_mago(m, ("SEMAJ",)).split("IF\n") if f'"{q}"' in b] for q, _, _ in m}
    assert all(tl.GUARDA in b for q in ("SPWI312", "SPWI309", "SPWI112") for b in blocos[q])
    assert all(tl.GUARDA not in b for q in ("SPWI408", "SPWI513") for b in blocos[q])
    assert "UVGUARDA" not in tl.roteiro_mago([x for x in m if x[1] != "brecha"], ("SEMAJ",))
    v = tl.revela(("SEMAJ",), 1, depois=12)
    assert v.index(f'SetGlobalTimer("UVGUARDA","GLOBAL",{tl.GUARDA_S})') < v.index("ForceSpellRES")
