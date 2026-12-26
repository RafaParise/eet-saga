import provar_plano_bolso as p

BOM = {"salvou": ("AR0700", 1, False), "carregou": ("AR0700", 1, False), "usou": ("AR4500", 1, True)}


def test_a_habilidade_fica_e_leva():
    assert p.comparar(BOM) == []
    assert len(p.comparar(BOM | {"carregou": ("AR0700", 0, False)})) == 1
    assert len(p.comparar(BOM | {"usou": ("AR0700", 1, False)})) == 1  # só a animação
    assert "imune" in p.comparar(BOM | {"carregou": ("AR0700", 1, True)})[0]
    assert p.comparar(BOM | {"salvou": ("AR0700", 0, False)})[0].startswith("SEM PROVA")


def test_cada_parada_vem_depois_do_save():
    um, dois = [a for _, a in p.primeira()], [a for _, a in p.segunda()]
    assert "SaveGame" in um[4] and "SaveGame" in dois[0] and "SaveGame" in dois[2] and "SPIN649" in dois[1]


def test_a_espera_cobre_as_fases():
    for fases, ate in ((p.primeira(), 6), (p.segunda(), 4)):
        esperas = sum(x.startswith("log:UVREF.faz.") for x in p.passos([(ate, "x")]))
        assert 40 * esperas > 1.5 * sum(ms for ms, _ in fases[:ate]) / 1000
