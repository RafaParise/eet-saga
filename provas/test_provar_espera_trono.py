"""o julgamento e o roteiro do provar_espera_trono.py, sem abrir o jogo"""
import provar_espera_trono as t

FORA, DENTRO = [(False, "AR0406")], [(True, "AR4500")]


def estado(muda=()):
    muda = dict(muda)

    def f(_caso, parada, quem):
        return muda.get((quem, parada), DENTRO if parada in ("dentro", "volta") else FORA)
    return f


def test_todos_voltam():
    assert [ok for ok, _ in t.julgar(["depois"], estado())] == [True] * 4


def test_quem_ficou_para_tras_e_quem_sumiu():
    js = t.julgar(["antes"], estado({("Ajantis", "volta"): FORA, **{("Kivan", x): [] for x in t.PARADAS}}.items()))
    d = {x.split()[1]: (ok, x) for ok, x in js}
    assert d["Ajantis"][0] is False and "ficou para tras" in d["Ajantis"][1]
    assert d["Kivan"][0] is False and "SUMIU em 'rua'" in d["Kivan"][1]


def test_sem_controle_nada_prova():
    assert {ok for ok, _ in t.julgar(["depois"], estado({("Keldorn", "volta"): FORA}.items()))} == {None}


def test_dobro_e_falta_de_save():
    js = dict((x.split()[1], ok) for ok, x in t.julgar(["depois"], estado({("Corwin", "volta"): DENTRO + FORA}.items())))
    assert js["Corwin"] is False and js["Kivan"] is True
    assert t.julgar(["depois"], lambda *_: None) == [(None, "depois: falta save")]


def test_o_roteiro_grava_toda_parada_que_o_julgamento_le():
    lua = " ".join(x for _ms, x in t.fases())
    for x in ("dentro", *t.PARADAS):
        assert f"uvLog('{x}.')" in lua and f"saves:{x},0" in t.passos()


def test_filme_do_trono_e_pulado_e_nao_so_esperado():
    q = t.passos().split()
    assert "pula:UVREF.chegou" in q and "log:UVREF.chegou" not in q
    assert q.index("saves:espera,0") < q.index("pula:UVREF.chegou") < q.index("saves:trono,0")
    n = next(i for i, x in enumerate(t.fases()) if "CUT100A" in x[1])
    assert f"log:UVREF.fase.{n + 1}[.]" in q, "so aperta Escape depois de a cena comecar (a marca n + 1 sai depois da fase n)"
