"""A conta dos 18 poderes com gente inventada."""
import medir_poderes_dos_seis as m


def gente(dano=10., vida=100.):
    return {"dano": dano, "vida": vida, "leva_g": .5, "leva_m": .5, "inimigo": 10, "ca": 0}


TIME = {q: gente() for q in m.SEIS.values()}


def test_sem_poder_nada_muda_e_quem_lanca_paga_a_rodada():
    assert abs(m.com(TIME, 10, [], True) - (60 * 600) ** .5) < 1e-9
    assert abs(m.com(TIME, 10, [("Kaira", m.NADA)], True) - (59 * 600) ** .5) < 1e-9
    assert abs(m.com(TIME, 10, [(None, m.NADA)], True) - (60 * 600) ** .5) < 1e-9


def test_teto_nunca_abaixo_do_real_e_mais_lutas_rendem_menos():
    r = {c: m.medir(TIME, 10, c) for c in m.e.CENARIOS}
    assert all(t >= x > 0 for t, x, *_ in r.values())
    assert r[1, 6][1] < r[1, 2][1] and r[3, 2][1] < r[1, 2][1]


def test_o_que_nao_vale_a_rodada_fica_fora():
    forte = {**TIME, "Valkyrja": gente(dano=500.)}
    assert "Entrar na Pedra" not in m.medir(forte, 10, (1, 2))[3]


def test_lei_pede_todos_os_dias():
    assert m.fortes({1: [30, 8, 9, 6], 5: [14, 4, 6, 2]}) == [1]


def test_tres_feiticos_so_no_nivel_3():
    assert set(m.poderes(TIME, 3, (1, 2))) - set(m.poderes(TIME, 2, (1, 2))) == set(m.NO_TRES)
