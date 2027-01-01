"""o juiz do provar_aerie_recusada.py: sem controle ou sem a saida dela, nao prova nada (01/01/2027)"""
import provar_aerie_recusada as m

FICA = (2, 3, "AR0607")


def test_juiz():
    assert m.julga({"fica": FICA, "recusa": (1, 3, "AR0607")})[0] == 0
    assert m.julga({"fica": FICA, "recusa": (1, 1, "")})[0] == 1
    assert m.julga({"fica": FICA, "recusa": (2, 3, "AR0607")})[0] == 2  # ela nem saiu
    assert m.julga({"fica": (2, 2, ""), "recusa": (1, 1, "")})[0] == 2
    assert m.julga({"fica": FICA})[0] == 2


def test_so_a_recusa_manda_embora():
    assert "EscapeArea()" in str(m.fases("recusa")) and "EscapeArea()" not in str(m.fases("fica"))
