"""O conferente da mina inundada separa defeito de falta de prova"""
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


def test_base_se_le():
    variaveis, _ = m.do_save(m.t.BASE)
    assert "CHAPTER" in variaveis
