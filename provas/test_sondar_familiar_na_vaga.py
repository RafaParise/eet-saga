"""o juiz do sondar_familiar_na_vaga.py"""
import sondar_familiar_na_vaga as s

SEIS = {"Player1": {}, **{f"UVT{i}": {} for i in range(5)}}
CINCO = {k: v for k, v in SEIS.items() if k != "UVT0"}
A = {"equipe": SEIS, "fora": {}}


def test_certo():
    assert s.julgar(A, {"equipe": CINCO, "fora": {"famfair": {"ea": 3}}})[1] == 0


def test_familiar_na_vaga_reprova():
    assert s.julgar(A, {"equipe": {**CINCO, "famfair": {}}, "fora": {}})[1] == 1
    assert s.julgar(A, {"equipe": CINCO, "fora": {"famfair": {"ea": 128}}})[1] == 1


def test_sem_prova():
    assert s.julgar(A, {"equipe": CINCO, "fora": {}})[1] == 2
    assert s.julgar(A, {"equipe": SEIS, "fora": {"famfair": {"ea": 3}}})[1] == 2


def test_nao_grava_entre_chamar_e_sair():
    f = [x for _, x in s.fases(lambda a: a, "")]
    chama, sai = (next(i for i, x in enumerate(f) if t in x) for t in ("SPWI123", "LeaveParty"))
    assert not any("SaveGame" in x for x in f[chama:sai + 1])
