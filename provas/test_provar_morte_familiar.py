import provar_morte_familiar as p


def x(con, vida, vivo):
    return {"con": con, "vida": vida, "vivo": vivo}


BOM = {"antes": x(16, 60, False), "tem": x(16, 72, True), "morreu": x(15, 56, False), "outro": x(15, 68, True)}


def test_paga_e_chama_outro():
    assert p.comparar(BOM) == []
    assert len(p.comparar(BOM | {"morreu": x(16, 72, False), "outro": x(16, 72, False)})) == 3
    assert p.comparar(BOM | {"morreu": x(16, 72, True)})[0].startswith("SEM PROVA")


def test_cada_parada_vem_depois_do_save():
    f = [a for _, a in p.fases()]
    assert all("SaveGame" in f[i - 2] for i in p.SALVA_EM) and not any("MoveToArea" in a for a in f)
