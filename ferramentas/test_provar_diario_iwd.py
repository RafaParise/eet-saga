import provar_diario_iwd as t

S = lambda dia: {"diario": {r: (s, 0, None) for r, s in dia.items()}, "mapa": {}}  # noqa: E731


def partida(fim):
    return {"antes": S({1: 1, 2: 1, 9: 0}), "id1105": S({}), "id9603": S({}), "iw6300": S(fim)}


def test_controle_tem_de_perder():
    assert t.julgar("sem", partida({1: 2, 2: 2, 9: 0}), [1, 2])[0]
    assert not t.julgar("sem", partida({9: 0}), [1, 2])[0]


def test_com_o_conserto_nada_some_e_tudo_fica_concluido():
    assert t.julgar("com", partida({1: 2, 2: 2, 9: 0}), [1, 2]) == (False, [])
    assert "seguem abertas" in t.julgar("com", partida({1: 1, 2: 2, 9: 0}), [1, 2])[1][0]
    assert "sumiu" in t.julgar("com", partida({1: 2, 2: 2}), [1, 2])[1][0]


def test_sem_save_ou_sem_anotacao_nao_e_resultado():
    assert t.julgar("com", {**partida({}), "id9603": None}, [1])[0]
    assert t.julgar("com", partida({}), [1, 2, 3])[0]


def test_acha_as_anotacoes_dos_dois_jeitos_do_roteiro():
    bloco = '{}OB\n' + "x\n" * 5 + '{} 0 0 0 0"" "" AC\n'
    assert t.citadas((bloco.format(263, 77) + bloco.format(235, 78) + bloco.format(173, 79)).encode()) == [77, 78]


def test_o_fim_do_iwd2_so_se_liga_ja_dentro_da_area():
    fs = [x for _, x in t.fases([1])]
    assert next(i for i, x in enumerate(fs) if "SH_LeaveSeveredHand" in x) > next(i for i, x in enumerate(fs) if "IW6300" in x)


def test_roteiro_que_nao_rodou_nao_prova_nada():
    fim = partida({1: 2, 2: 1, 9: 0})
    assert t.julgar("com", fim, [1, 2], {"id1105": [1], "iw6300": [2]}) == (True, ["o fim nao rodou em iw6300"])
    assert t.julgar("com", partida({1: 2, 2: 2, 9: 0}), [1, 2], {"id1105": [1], "iw6300": [2]}) == (False, [])
    assert not t.julgar("sem", partida({9: 0}), [1, 2], {"id1105": [1], "iw6300": [2]})[0]


def test_a_fala_aberta_nao_prende_a_equipe():
    assert t.GANCHOS["name 'WORLD_DIALOG_CONFIRM'"] == "uvFala()" and "name 'CHAPTER'" in t.GANCHOS
