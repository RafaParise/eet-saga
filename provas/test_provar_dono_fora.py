import provar_dono_fora as p


def x(dentro, vida, dona, bicho, equipe="AR0700"):
    return {"dentro": dentro, "vida": vida, "dona": dona, "bicho": bicho and (bicho, 5), "equipe": equipe}


def test_o_familiar_fica_com_a_dona():
    s = {"antes": x(True, 30, "AR0700", None), "junto": x(True, 42, "AR0700", "AR0700"), "saiu": x(False, 42, "AR0607", "AR0607"),
         "longe": x(False, 42, "AR0607", "AR0607", "AR0800"), "voltou": x(True, 42, "AR0800", "AR0800", "AR0800")}
    assert p.comparar(s) == []
    assert len(p.comparar(s | {"longe": x(False, 42, "AR0607", "AR0800", "AR0800")})) == 1  # seguiu a equipe em vez dela
    assert len(p.comparar(s | {"saiu": x(False, 30, "AR0607", "AR0607")})) == 1
    assert p.comparar(s | {"junto": x(True, 30, "AR0700", None)})[0].startswith("SEM PROVA")


def test_a_ordem_das_paradas():
    f = [a for _, a in p.fases()]
    assert all("SaveGame" in f[i - 1] for i in (3, 5, 7, 9, 12)) and "LeaveParty" in f[5] and "saves:voltou,5" in p.passos()
