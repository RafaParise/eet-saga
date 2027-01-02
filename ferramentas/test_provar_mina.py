"""O conferente da mina inundada separa defeito de falta de prova"""
from folga_das_esperas import folgas
import provar_mina as m

FIM, V = "UVREF viaja\nUVREF chegou\nUVREF fim\n", {"FLOODED": 2, "CHAPTER": 5}


def test_julgar():
    assert m.julgar(FIM, "BG1800", V, {m.ANOTACAO})[0] == 0
    assert m.julgar(FIM, "BG1800", V | {"CHAPTER": 4}, set())[0] == 1
    assert m.julgar(FIM, "BG1800", V, set())[0] == 1
    assert m.julgar(FIM, "BG2600", V, {m.ANOTACAO})[0] == 2
    assert m.julgar(FIM, "BG1800", V | {"SPRITE_IS_DEADDAVAEORN": 1}, {m.ANOTACAO})[0] == 2
    assert m.julgar("UVREF viaja\n(o jogo morreu)", None, {}, set())[0] == 1
    assert m.julgar("UVREF ERRO x\n", None, {}, set())[0] == 2


def test_prendeu_so_depois_do_prazo_inteiro():
    meio, passou = "UVREF viaja\nUVREF chegou\n", "nao veio no log: UVREF.fim\n"
    assert m.julgar(meio + passou, None, {}, set()) == (1, "o jogo prendeu antes do fim")
    assert m.julgar("UVREF viaja\nnao veio no log: UVREF.chegou\n", None, {}, set())[0] == 1
    assert m.julgar(meio, None, {}, set())[0] == 2  # a prova foi encerrada, o prazo nao passou
    assert m.julgar("nao veio no log: UVREF.viaja\n", None, {}, set())[0] == 2  # nem chegou a viajar
    assert m.julgar(meio + "nao veio no log: UVREF.fim (o jogo morreu)\n", None, {}, set()) == (1, "o jogo CAIU")


def test_a_espera_sobra_mesmo_com_a_maquina_cheia():
    f = folgas(m.fases(), m.PASSOS)
    assert list(f) == ["chegou", "fim"] and min(f.values()) > 2.5, f
    assert min(folgas(m.fases(), m.PASSOS.replace("log:UVREF.fim log:UVREF.fim", "log:UVREF.fim")).values()) < 2  # a conta enxerga a espera curta de antes


def test_base_se_le():
    variaveis, _ = m.do_save(m.t.BASE)
    assert "CHAPTER" in variaveis
