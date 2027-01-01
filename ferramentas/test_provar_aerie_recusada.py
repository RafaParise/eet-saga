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


def test_espera_mais_do_que_as_fases_levam_ate_o_meio():
    """01/01/2027, rodada 6: as fases levam 52 s ate o `meio`, e o passo `log` desiste aos 45: falta save nos dois casos"""
    from pathlib import Path
    import re
    texto = Path(m.__file__).read_text()
    n = re.search(r"espera:(\d+) log:UVREF.meio", texto)
    fases = m.fases("recusa")
    ate = next(k for k, (_, x) in enumerate(fases) if "'meio'" in x)
    assert n and 45 + int(n[1]) >= sum(ms for ms, _ in fases[1:ate + 1]) / 1000 + 5
