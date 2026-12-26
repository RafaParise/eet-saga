import provar_captura as c


def test_a_captura_acusa_o_familiar_que_some(monkeypatch):
    monkeypatch.setattr(c.pp.c, "diferencas", lambda x, y: [] if x == y else [f"vida max {x} -> {y}"])

    def s(area, vida, bicho):
        return {"area": area, "fichas": dict(zip("abc", vida))}, {"fora": {f"uvfam{i}": {"area": bicho, "ea": 3, "itens": []} for i in range(3)}}
    antes, certo, hoje = s("BD0103", (16, 20, 30), "BD0103"), s("AR0602", (22, 26, 36), "AR0602"), s("AR0602", (10, 14, 24), "")
    junta = lambda x, y: ([x[0], y[0]], [x[1], y[1]])  # noqa: E731
    assert c.comparar(*junta(antes, certo), True) == []
    assert len(c.comparar(*junta(antes, hoje), False)) == 6
    assert c.comparar(*junta((antes[0], {"fora": {}}), certo), True)[0].startswith("SEM PROVA")


def test_a_cena_e_a_da_emboscada():
    f = [x for _, x in c.fases()]
    assert "SPWI123" in f[1] and "SaveGame" in f[4] and "BD6100" in f[5] and "bd_finale" in f[6] and "uvSemImoen" in f[8] and "SaveGame" in f[10] and "log:UVREF.faz.11[.]" in c.passos()
