import provar_dono_fora as p


def x(dentro, vida, dona, bicho, equipe="AR0700", forma=10, ea=3, vezes=1):
    return {"dentro": dentro, "vida": vida, "dona": dona, "bicho": bicho and (bicho, 5), "equipe": equipe, "forma": forma, "ea": ea, "vezes": vezes}


def test_o_familiar_fica_com_a_dona():
    s = {"antes": x(True, 30, "AR0700", None), "junto": x(True, 42, "AR0700", "AR0700"), "saiu": x(False, 42, "AR0607", "AR0607"),
         "longe": x(False, 42, "AR0607", "AR0607", "AR0800"), "voltou": x(True, 42, "AR0800", "AR0800", "AR0800"),
         "seguiu": x(True, 42, "AR0700", "AR0700"), "idade": x(True, 54, "AR0700", "AR0700", forma=18)}
    assert p.comparar(s) == []
    assert len(p.comparar(s | {"longe": x(False, 42, "AR0607", "AR0800", "AR0800")})) == 1  # seguiu a equipe em vez dela
    assert len(p.comparar(s | {"saiu": x(False, 30, "AR0607", "AR0607")})) == 1
    assert len(p.comparar(s | {"seguiu": x(True, 42, "AR0700", "AR0800")})) == 1  # voltou, mas ficou para trás na viagem
    assert len(p.comparar(s | {"voltou": x(True, 42, "AR0800", "AR0800", "AR0800", ea=128)})) == 1
    assert len(p.comparar(s | {"idade": x(True, 42, "AR0700", "AR0700")})) == 2  # nem a forma nem a vida do Trono
    assert len(p.comparar(s | {"voltou": x(True, 42, "AR0800", "AR0800", "AR0800", vezes=2)})) == 1  # em dobro no save
    assert p.comparar(s | {"junto": x(True, 30, "AR0700", None)})[0].startswith("SEM PROVA")


def test_a_ordem_das_paradas():
    f = [a for _, a in p.fases()]
    assert all("SaveGame" in f[i - 1] for i in p.SALVA_EM) and "LeaveParty" in f[5] and "saves:idade,4" in p.passos() and "Chapter" in f[14]
