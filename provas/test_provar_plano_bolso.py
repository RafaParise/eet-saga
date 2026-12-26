import provar_plano_bolso as p

BOM = {"salvou": ("AR5000", 2), "carregou": ("AR5000", 2), "usou": ("AR4500", 2)}


def test_a_habilidade_fica_e_leva():
    assert p.comparar(BOM) == []
    assert len(p.comparar(BOM | {"carregou": ("AR5000", 0)})) == 1
    assert len(p.comparar(BOM | {"usou": ("AR5000", 2)})) == 1  # só a animação
    assert p.comparar(BOM | {"salvou": ("AR5000", 0)})[0].startswith("SEM PROVA")


def test_cada_parada_vem_depois_do_save():
    um, dois = [a for _, a in p.primeira()], [a for _, a in p.segunda()]
    assert "SaveGame" in um[4] and "SaveGame" in dois[0] and "SaveGame" in dois[2] and "SPIN649" in dois[1]
