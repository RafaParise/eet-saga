import provar_evocados as v

LIM = (5, 1)


def test_janelas_saem_do_log():
    log = "UVREF janela antes quadros 450 ms 15000 maior 60\nUVREF janela depois quadros 300 ms 15000 maior 2500\n"
    assert v.janelas(log) == {"antes": (30.0, 60), "depois": (20.0, 2500)}


def test_julgar_conta_certa_errada_e_sem_prova():
    js = {"antes": (30.0, 60), "depois": (29.0, 70)}
    assert v.julgar(LIM, (5, 1, 8), js)[0] == 0
    assert v.julgar(LIM, (9, 1, 8), js)[0] == 1  # o limite nao valeu
    assert v.julgar(LIM, (5, 2, 8), js)[0] == 1
    assert v.julgar(LIM, (5, 1, 0), js)[0] == 1  # o inimigo teve limite, ou nao evocou
    assert v.julgar(LIM, None, js)[0] == 2 and v.julgar(LIM, (5, 1, 8), {"antes": (30.0, 60)})[0] == 2
    assert "CONGELOU" in v.julgar(LIM, (5, 1, 8), {"antes": (30.0, 60), "depois": (3.0, 2500)})[1]


def test_a_equipe_tenta_passar_do_limite_e_o_celestial_vem_antes():
    quem = [("deva" if "UVEVOD" in x else "comum") for _, x in v.fases(LIM) if "Player1,ApplySpellRES" in x]
    assert quem == ["deva"] * 2 + ["comum"] * (5 + v.A_MAIS)
    assert sum("UVINI0" in x and "ApplySpellRES" in x for _, x in v.fases(LIM)) == v.DO_INIMIGO


def test_limites_da_tabela_do_jogo():
    assert v.limites("2DA       V1.0\n0\n          LIMIT\nNORMAL    5\nCELESTIAL 1\n") == LIM
