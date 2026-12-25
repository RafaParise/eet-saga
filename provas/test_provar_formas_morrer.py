import collections

import provar_formas_morrer as m


def r(corpo="0x5600", itens=(), efeitos=(), **k):
    return {"corpo": corpo, "estado": "0x1", "itens": list(itens), "efeitos": collections.Counter(efeitos), "tintas": {}, **k}


HUMANO, URSO = r(), r("0x5600", ["CDBRBR"], [(53, "")])


def caso(**k):
    base = {"antes": (HUMANO, False), "forma": (URSO, False), "carregado": (URSO, False), "morto": (URSO, True), "vivo": (HUMANO, False), "volta": (HUMANO, False)}
    return m.julgar("SPIN155", {**base, **k})


def test_volta_normal_ou_inteira_na_forma_passa():
    assert caso()[:2] == ([], [])
    assert caso(vivo=(URSO, False))[:2] == ([], [])


def test_meia_forma_e_resto_reprovam():
    assert caso(vivo=(r("0x5600", ["CDBRBR"], []), False), volta=(URSO, False))[0]
    assert caso(vivo=(r("0x7f01", [], []), False))[0]


def test_recarga_que_muda_reprova():
    assert "carregar" in caso(carregado=(HUMANO, False))[0][0]


def test_sem_morte_ou_sem_forma_nao_e_prova():
    assert caso(morto=(URSO, False))[1] == ["nao morreu"]
    assert caso(forma=(HUMANO, False), carregado=(HUMANO, False))[1] == ["a forma nao entrou"]


def test_fases_tem_os_seis_saves_e_a_recarga():
    t = " ".join(x for _, x in m.fases([("SPIN155", ["0x7e01"])] * 5, (100, 100)))
    assert t.count("SaveGame") == 6 and t.index("UVSUJO") < t.index("LoadGame") < t.index("Kill(") < t.index("SPPR712")


def test_recarrega_um_save_que_existe_e_para_para_a_foto():
    """25/12: pedia o -3 com so dois saves feitos; o jogo ignora em silencio e a prova seguia sem recarregar"""
    fs = m.fases([("SPIN155", ["0x7e01"])] * 5, (100, 100))
    t = " ".join(x for _, x in fs)
    assert t[:t.index("LoadGame")].count("SaveGame(1)") == 2 and "Gravação-Rápida-2')" in t
    assert all(ms >= 4000 for ms, x in fs if "uvLog('fez " in x)


def test_cor_perdida_na_morte_conta_a_parte_e_nao_esconde_sobra():
    cor, urso = {**HUMANO, "tintas": {1: 86}}, {**URSO, "tintas": {1: 86}}
    base = {"antes": (cor, False), "forma": (urso, False), "carregado": (urso, False)}
    assert caso(**base)[0] == [m.PERDEU]
    assert caso(**base, vivo=(cor, False), volta=(cor, False))[0] == []
    com_sobra = caso(**base, vivo=(r("0x7f01"), False), volta=(r("0x7f01"), False))[0]
    assert m.PERDEU in com_sobra and any("corpo" in x for x in com_sobra)
