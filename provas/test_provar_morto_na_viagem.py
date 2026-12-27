"""provar_morto_na_viagem: o que a comparação cobra"""
import provar_morto_na_viagem as m

A = {"antes": "BG1000", "chegada": "ID1006", "volta": "BG1000"}


def caso(**muda):
    return {p: {m.MORTA: muda.get(p, [(False, a, m.ida.FAMILIAR, True, 0)])} for p, a in A.items()}


def test_certo_e_cada_defeito():
    assert m.comparar(caso(), A) == []
    assert "0 vezes" in m.comparar(caso(chegada=[]), A)[0]
    assert "ficou em BG1000" in m.comparar(caso(chegada=[(False, "BG1000", 3, True, 0)]), A)[0]
    assert "sozinha" in m.comparar(caso(volta=[(False, "BG1000", 3, False, 0)]), A)[0]
    assert "2 vezes" in m.comparar(caso(volta=[(False, "BG1000", 3, True, 0)] * 2), A)[0]
    assert m.comparar(caso(antes=[(False, "BG1000", 128, True, 0)]), A)[0].startswith("SEM PROVA")


def test_a_morte_nao_muda_a_conta_das_fases():
    assert len(m.extras()) == len(m.extras_dele()) and m.extras()[-1][1].count("Kill(") == 2


def test_ressuscitar():
    morta, viva = {m.MORTA: [(False, "ID1006", 3, True, 0)]}, {m.MORTA: [(False, "ID1006", 3, False, 0)]}
    assert m.comparar_viva(morta, viva, "ID1006") == []
    assert m.comparar_viva(morta, morta, "ID1006") and m.comparar_viva(morta, {m.MORTA: [(False, "ID1006", 128, False, 0)]}, "ID1006")
    assert m.comparar_viva(viva, viva, "ID1006")[0].startswith("SEM PROVA")
