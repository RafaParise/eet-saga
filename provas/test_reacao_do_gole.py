import reacao_do_gole as r

T = lambda s: f"INFO: m_sGlobalName=UVQGIRO,m_nValue={s * 15}"  # noqa: E731
D = "INFO: LUA: UVREF DIARIO "
DANO = lambda n, q="Abdel": f"{D}{q}: Sofreu {n} de dano corte de Chefe (1 de dano bônus)"  # noqa: E731
GOLE = D + "Abdel: *Bebe.*"


def test_mede_do_limiar_ate_o_gole_e_ate_a_morte():
    l = [T(10), DANO(50), T(12), DANO(1), T(14), GOLE, T(20), DANO(40), T(23), D + "Abdel: Morreu", T(40), DANO(9)]
    assert r.reacoes(l, "Abdel", 100) == [(12, 2, True), (20, 3, False)]  # 50 de 100 ainda nao e abaixo de metade


def test_gole_que_nao_basta_reabre_a_conta():
    assert r.reacoes([T(5), DANO(90), T(6), GOLE, T(9), GOLE, T(12), "UVREF VENCEU em 7"], "Abdel", 100) == [(5, 1, True), (6, 3, True)]


def test_dos_outros_nao_conta_e_gole_antes_nao_passa_do_cheio():
    l = [T(1), GOLE, DANO(99, "Chefe"), D + "Chefe: *Bebe.*", T(2), DANO(51), T(3), "UVREF TEMPO"]
    assert r.reacoes(l, "Abdel", 100) == [(2, 1, False)]
    assert r.reacoes(l, "Abdel", 100, limiar=40) == []


def test_pasta_sem_registro_sai_2(tmp_path):
    assert r.main(["--vida", "100", str(tmp_path)]) == 2
