import experiencia_por_jogo as e


def test_legado_bate_com_os_diarios():
    assert [e.no_legado(x) for x in (3001, 4000, 40000, 0)] == [7002, 9000, 81000, 0]


def test_caminho_na_ordem_da_saga():
    r = {"SoD": {"soma": 200}, "BG1": {"soma": 100}, "IWD1": {"soma": 1000}}
    assert e.caminho(r, 0.5, 10) == {"BG1": 60, "IWD1": 560, "SoD": 660}


def test_premio_de_conversa_e_por_pessoa():
    p = e.premios(b'~AddexperienceParty(6000)~ AddXP2DA("plot01a") AddXP2DA("smith")', False, {})
    assert p == {("party", 6000), ("2da", "PLOT01A"), ("2da", "SMITH")}
    l = {"PLOT01A": "P_12000", "SMITH": "30000"}
    assert sorted(e.por_pessoa(x, l, 6) for x in p) == [1000, 2000, 30000]


def test_premio_de_roteiro_compilado():
    b = b"RS\nRE\n100AC\n178OB\nOB\nOB\nOB\nOB\nOB\n600 0 0 0 0\"\" \"\" AC\nRE\nRS\n"
    assert e.premios(b, True, {178: "party"}) == {("party", 600)} and not e.premios(b, True, {9: "party"})
