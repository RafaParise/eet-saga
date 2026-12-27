"""a montagem do roteiro, a uniao com o da area e a leitura das respostas (sem jogo)"""
import sondar_gatilhos as s


def test_roteiro_uma_variavel_por_gatilho():
    t = s.roteiro(['PartyHasItem("x")', "See([FAMILIAR])"], "A")
    assert t.count("IF") == 3 and "UVSA00" in t and 'See([FAMILIAR])\nTHEN\n  RESPONSE #100\n    SetGlobal("UVSA02"' in t


def test_por_cima_mantem_o_velho_inteiro():
    assert s.por_cima(b"SC\nCR\nvelho\nCR\nSC\n", b"SC\nCR\nnovo\nCR\nSC\n") == b"SC\nCR\nnovo\nCR\nCR\nvelho\nCR\nSC\n"


def test_sem_criatura_nao_ha_resposta():
    assert s.respostas({"uvsa00": 1}, ["g"]) is None
    assert s.respostas({"uvsa00": 1, "uvsb00": 1, "uvsb01": 1}, ["g"]) == [("g", [False, True])]
