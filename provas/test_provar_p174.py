import pytest

q = pytest.importorskip("provar_p174")


def z(**k):
    return {"fichas": 60, "atacantes": 20, "sosias novos": 4, "zumbis vivos": 0, "falou": None, **{f"zumbis {n}": v for n, v in zip(("antes", "ordem", "magia", "golpe"), (0, 12, 24, 36))}, **k}


def certo(parte, caso, **k):
    return [ok for ok, _ in q.julgar({(parte, caso): z(**k)})][0]


def test_sosias_o_velho_tem_de_errar_e_o_novo_acertar():
    assert certo("s", "velho", **{"sosias novos": 19}) and certo("s", "novo")
    assert not certo("s", "novo", **{"sosias novos": 19}) and not certo("s", "velho")
    assert certo("s", "novo", atacantes=19) is None and certo("s", "novo", **{"sosias novos": 0}) is False


def test_zumbi_de_pe_nao_conta_como_erro_da_conta():
    assert certo("z", "novo", **{"zumbis golpe": 35, "zumbis vivos": 1})
    assert not certo("z", "novo", **{"zumbis golpe": 35})
    assert certo("z", "novo", fichas=0) is None


@pytest.mark.parametrize("parte, caso, falou, quer", [("l", "novo", 1, True), ("l", "novo", 0, False), ("e", "velho", 1, True), ("e", "novo", 1, False), ("e", "novo", 0, True), ("e", "novo", None, None)])
def test_fala(parte, caso, falou, quer):
    assert certo(parte, caso, falou=falou) is quer


def test_a_parte_leva_so_o_que_e_dela():
    arq = {"uvs00.cre": b"", "uvz00.cre": b"", "uvzfogo.spl": b"", "uvpreso.cre": b"", "uvlivre.cre": b"", q.fala.QUEM + ".dlg": b""}
    cria = ['x"uvs00"', 'x"uvz00"']
    assert [sorted(q.so(arq, cria, p)[0]) for p in "sze"] == [["uvs00.cre"], ["uvz00.cre", "uvzfogo.spl"], sorted([q.fala.QUEM + ".dlg", "uvpreso.cre"])]
    assert q.so(arq, cria, "s")[1] == ['x"uvs00"']
