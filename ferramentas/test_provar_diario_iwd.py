import provar_diario_iwd as t

S = lambda dia: {"diario": {r: (s, 0, None) for r, s in dia.items()}, "mapa": {}}  # noqa: E731
ANTES = S({1: 1, 2: 1, 9: 0})


def test_controle_tem_de_perder():
    assert t.julgar("sem", ANTES, S({1: 2, 2: 2, 9: 0}), [1, 2])[0]
    assert not t.julgar("sem", ANTES, S({9: 0}), [1, 2])[0]


def test_com_o_conserto_nada_some_e_tudo_fica_concluido():
    assert t.julgar("com", ANTES, S({1: 2, 2: 2, 9: 0}), [1, 2]) == (False, [])
    assert "seguem abertas" in t.julgar("com", ANTES, S({1: 1, 2: 2, 9: 0}), [1, 2])[1][0]
    assert "sumiu" in t.julgar("com", ANTES, S({1: 2, 2: 2}), [1, 2])[1][0]


def test_sem_save_ou_sem_anotacao_ou_sem_o_roteiro_nao_e_resultado():
    assert t.julgar("com", ANTES, None, [1])[0] and t.julgar("com", None, ANTES, [1])[0]
    assert t.julgar("com", ANTES, S({}), [1, 2, 3])[0]
    assert t.julgar("com", ANTES, ANTES, [1, 2]) == (True, ["o fim nao rodou"])


def test_acha_as_anotacoes_dos_dois_jeitos_do_roteiro():
    bloco = '{}OB\n' + "x\n" * 5 + '{} 0 0 0 0"" "" AC\n'
    assert t.citadas((bloco.format(263, 77) + bloco.format(235, 78) + bloco.format(173, 79)).encode()) == [77, 78]


def test_o_fim_do_iwd2_so_se_liga_ja_dentro_da_area_e_os_outros_antes_de_entrar():
    for n, marca, dentro in (("iw6300", "SH_LeaveSeveredHand", True), ("id1105", "IWDEET_IWD1_COMPLETE", False)):
        fs = [x for _, x in t.fases([1], n, 7)]
        assert (next(i for i, x in enumerate(fs) if marca in x) > next(i for i, x in enumerate(fs) if "uvVai(" in x)) == dentro


def test_cada_fim_liga_sozinho_a_vitoria_dele():
    assert all(any(k in " ".join(x for _, x in t.fases([1], n, 7)) for k in ("IWD1_COMPLETE", "HOW_COMPLETE", "SH_LeaveSeveredHand")) for n in t.ROTEIROS)


def test_o_fim_do_iwd1_nao_abre_cena_nenhuma():
    """HOW_COMPLETE junto da vitoria abria a volta (idtoEET), que levava a equipe a taverna, presa na cena de Hrothgar; END_PORTAL em 0 abre a conversa de antes da luta"""
    x = t.PREPARO["id1105"]
    assert "IWDEET_HOW_COMPLETE" not in x and x["Move_To_HoW"] == 1 and x["END_PORTAL"] == 1


def test_tira_so_a_cena_e_acha_o_lugar():
    b = b'16399 2 0 0 0 "GLOBALSH_LeaveSeveredHand" "" OB\n16399 1 0 0 0 "GLOBALSH_LeaveSeveredHand" "" OB\n177 0 0 0 0"GLOBALUVLUGAR" "" AC\n'
    assert t.sem_cena(b) == b.replace(b"16399 2 ", b"16399 99 ") and t.lugar(b) == 177


def test_a_fala_aberta_nao_prende_a_equipe():
    assert t.GANCHOS["name 'WORLD_DIALOG_CONFIRM'"] == "uvFala()" and "name 'CHAPTER'" in t.GANCHOS


def test_controle_na_candidata_volta_a_apagar():
    """27/12: na candidata o 1770 ja esta instalado, os dois casos eram iguais e a prova dava sempre "sem prova"."""
    b = b"AC\n235OB\n0 0 0 0 0\"\" \"\" OB\n1235OB\nAC\n263OB\n"
    assert t.sem_conserto(b) == b.replace(b"\n235OB", b"\n263OB")
    assert t.sem_conserto(t.sem_conserto(b)) == t.sem_conserto(b)
