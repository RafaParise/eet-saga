"""o juiz do sondar_fala_uma_vez.py e a fonte das conversas de mentira"""
import sondar_fala_uma_vez as s

UM = {"uvfc1": 1, "uvfc2": 1, "uvfc3": 1, "uvfcf": 2, "uvfim1": 1, "uvfim2": 1, "uvfim3": 1, "uvsc1": 5, "uvsc2": 0, "uvsc3": 4, "uvsc4": 3}
DOIS = {**UM, "uvfcf": 3}


def test_certo():
    assert s.julgar(UM, DOIS)[1] == 0


def test_defeitos_e_falta_de_prova():
    assert s.julgar({**UM, "uvfc1": 2}, DOIS)[1] == 1  # repetiu
    assert s.julgar({**UM, "uvfcf": 1}, DOIS)[1] == 1  # a vizinha nao foi para a final
    assert s.julgar({**UM, "uvsc4": 2}, DOIS)[1] == 1  # calada uma vez
    assert s.julgar(UM, {**DOIS, "uvfc2": 2})[1] == 1  # voltou depois de carregar
    assert s.julgar({}, {})[1] == 2


def test_a_final_e_a_ultima_e_o_sorteio_e_completo():
    f = s.fonte()
    assert f["uvfim"].rstrip().splitlines()[-1].startswith("IF ~True()~") and f["uvfim"].count('"GLOBAL",0)') == 3
    assert [f"RandomNum(4,{k})" in f["uvsor"] for k in (1, 2, 3, 4)] == [True] * 4


def test_so_fala_pelo_console():
    um, dois = s.cenas(lambda a: a)
    assert sum("UVFIM" in a for _, a in um) == 5 and sum("UVSOR" in a for _, a in um) == s.SORTE and sum("UVFIM" in a for _, a in dois) == 1


def test_nada_de_bit_na_conversa():
    assert not any("Bit" in d for d in s.fonte().values())
