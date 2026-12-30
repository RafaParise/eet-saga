"""o juiz do provar_preconceito.py"""
import copy

import provar_preconceito as p

M = {"racas": {k: {r: int(r == v[-1]) for r in p.RACAS} for k, v in p.GENTE.items()}, "humano": {k: dict.fromkeys(p.RACAS, 0) for k in p.GENTE}}
D, L = {"racas": [1, 271737], "humano": [1, 271737]}, {"racas": True, "humano": True}


def test_certo():
    assert p.julgar(M, D, [1], L)[1] == 0


def test_defeitos():
    m = copy.deepcopy(M); m["racas"]["padre"]["duergar"] = 0  # noqa: E702
    assert p.julgar(m, D, [1], L)[1] == 1  # calou
    m = copy.deepcopy(M); m["racas"]["padre"]["anao"] = 1  # noqa: E702
    assert p.julgar(m, D, [1], L)[1] == 1  # o duergar ouviu tambem a do anao
    m = copy.deepcopy(M); m["humano"]["lojista"]["drow"] = 1  # noqa: E702
    assert p.julgar(m, D, [1], L)[1] == 1
    assert p.julgar(M, {**D, "racas": [1]}, [1], L)[1] == 1  # perdeu registro
    assert p.julgar(M, {"racas": [1], "humano": [1]}, [1], L)[1] == 1  # diario igual porque ninguem conversou
    assert p.julgar(M, D, [1], {**L, "racas": False})[1] == 1


def test_fora_do_save_nao_e_prova():
    m = copy.deepcopy(M); m["humano"]["padre"] = None  # noqa: E702
    assert p.julgar(m, D, [1], L)[1] == 2


def test_so_a_partida_das_racas_muda_a_raca():
    com, sem = (" ".join(x for _, x in p.cena(lambda a: a, r)) for r in (True, False))
    assert com.count("ChangeRace") == 3 and "ChangeRace" not in sem and "SUBRACE" not in sem
