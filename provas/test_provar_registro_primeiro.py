"""o juiz do provar_registro_primeiro.py"""
import provar_registro_primeiro as p

FIM = ["passo 1", "salvou."] + [x for i in range(p.MAIS) for x in ("diz bandit", f"passo {i + 2}")]


def test_certo():
    assert p.julgar([1], [1, *p.DEVE], FIM)[1] == 0


def test_defeitos():
    assert p.julgar([], list(p.DEVE)[1:], FIM)[1] == 1  # falta um
    assert p.julgar([], [*p.DEVE, 205815], FIM)[1] == 1  # em dobro
    assert p.julgar([], list(p.DEVE), FIM[:-1])[1] == 1  # calou na ultima
    assert p.julgar([205815], list(p.DEVE), FIM)[1] == 2


def test_doze_conversas_doze_registros():
    assert sum(n for _, n in p.VEZES) == len(p.DEVE) == 12


def test_linha_repetida_conta():
    assert p.linhas_do_log("INFO: LUA: UVREF diz bandit\nx\nINFO: LUA: UVREF diz bandit\n") == ["diz bandit"] * 2
