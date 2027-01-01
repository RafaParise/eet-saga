import dados_do_feitico as d

D = "INFO: LUA: UVREF DIARIO "
LOG = "\n".join([
    "INFO: LUA: UVREF dificuldade 5 legado 1 semdobro 0",
    D + "Kieran Nye: Bola de Fogo : Guerreiro", D + "Guerreiro: Sofreu 500 de dano mágico de Kieran Nye (1 de dano bônus)",  # antes do feitico: nao conta
    D + "Kieran Nye: Murchamento Horrendo de Abi-Dalzim : Guerreiro",
    D + "Espada Mágica: Kieran Nye causou 90 de dano em Espada Mágica",
    D + "Mago 2: Salvamento contra Feitiço", D + "Mago 2: Sofreu 90 de dano mágico de Kieran Nye (90 de dano bônus)",
    D + "Paladino: Sofreu 180 de dano mágico de Kieran Nye (180 de dano bônus)",
    D + "Guerreiro: Sofreu 7 de dano mágico de Outro (7 de dano bônus)",
])


def test_le_quem_passou_e_quem_e_da_equipe():
    assert d.ler(LOG, "Kieran Nye", "Murchamento") == [("Espada Mágica", 90, False, False), ("Mago 2", 90, True, True), ("Paladino", 180, False, True)]


def test_le_as_duas_formas_do_registro():
    assert d.ler(LOG.replace("Kieran Nye: Murchamento", "Kieran Nye: Lançando Murchamento"), "Kieran Nye", "Murchamento") == d.ler(LOG, "Kieran Nye", "Murchamento") != []


def test_desfaz_a_metade_e_o_dobro():
    g = d.ler(LOG, "Kieran Nye", "Murchamento")
    assert d.dados(g, 8, True) == 20  # os tres contam 90 de dano inteiro
    assert d.dados(g, 8, False) > 20 and d.dados([], 8, True) is None


def test_golpe_longe_do_feitico_nao_conta():
    longe = LOG.replace(D + "Espada", "x\n" * 200 + D + "Espada")
    assert d.ler(longe, "Kieran Nye", "Murchamento") == []


def test_saida(tmp_path, capsys):
    (tmp_path / "luta-0").mkdir(); (tmp_path / "luta-0/jogo.log").write_text(LOG)
    assert d.principal(["Kieran Nye", "Murchamento", str(tmp_path)]) == 0 and "20.0 dados" in capsys.readouterr().out
    assert d.principal(["Ninguem", "Murchamento", str(tmp_path)]) == 2
    assert d.principal([]) == 2


def test_no_normal_o_registro_diz_sofre_e_desconta_a_resistencia():
    log = "\n".join(["UVREF dificuldade 5 legado 0 semdobro 0", D + "Kieran Nye: Murchamento Horrendo : Kaira", D + "Kaira: Salvamento contra Feitiço", D + "Kaira: Sofre 22 de dano mágico de Kieran Nye (14 de dano resistido)"])
    assert d.ler(log, "Kieran Nye", "Murchamento") == [("Kaira", 36, True, False)]  # 01/01: a serie normal saiu sem medida nenhuma
    assert d.dados(d.ler(log, "Kieran Nye", "Murchamento"), 8, False) == 16
