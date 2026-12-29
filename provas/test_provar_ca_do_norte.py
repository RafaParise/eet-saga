"""provar_ca_do_norte.py: a conta do certo e do errado, sem abrir o jogo"""
import provar_ca_do_norte as p

NU = {"A": [5], "M": [0], "C": [0]}


def com(a, m, c, nu=NU):
    return {g: nu[g] + [x] for g, x in zip("AMC", (a, m, c))}


def roda(itens, antes, depois):
    return p.julgar([p.NU, "x"], {"x": itens}, antes, depois)


DEFLEXAO = ([(3, 2)], [(3, 0)])


def test_deflexao_certa():
    linhas, falta, erro = roda(DEFLEXAO, com(5, -3, 0), com(2, 0, 0))
    assert (falta, erro) == (0, 0) and linhas[0].startswith("certo")


def test_o_que_nao_mudou_reprova():
    assert roda(DEFLEXAO, com(5, -3, 0), com(5, -3, 0))[1:] == (0, 1)
    assert roda(([(3, 2)], [(3, 2)]), com(5, -3, 0), com(5, -3, 0))[1:] == (0, 1)


def test_bonus_em_dobro_reprova():
    assert roda(DEFLEXAO, com(5, -3, 0), com(2, -3, 0))[1:] == (0, 1)


def test_placa_com_ca_de_base():
    placa = ([(1, 1), (4, 8), (3, 4), (3, 2)], [(1, 16), (4, 8), (3, 4), (3, 2)])
    assert roda(placa, com(5, -3, -1), com(1, -3, 0))[1:] == (0, 0)


def test_sem_leitura_e_falta_e_nao_erro():
    assert roda(DEFLEXAO, com(5, -3, 0), com(None, 0, 0))[1:] == (1, 0)
    assert roda(DEFLEXAO, com(5, -3, 0), {})[1:] == (1, 0)


def test_heroi_sem_item_tem_de_ser_o_mesmo_nas_duas():
    assert roda(DEFLEXAO, com(5, -3, 0), com(2, 0, 0, {"A": [4], "M": [0], "C": [0]}))[1:] == (1, 0)


def test_leituras_so_valem_se_as_duas_dizem_o_mesmo():
    ls = [f"le{g} {k} {5 - p.MEIO} {(7 if k else 8) - p.MEIO} 0 ." for k in (0, 1) for g in p.STATS]
    assert p.leituras(ls, 3) == {g: [5, None, None] for g in p.STATS}


def test_cada_numero_tem_o_seu_bloco_no_roteiro():
    r = p.roteiro()
    assert r.count("IF\n") == r.count("END\n") == sum(len(v) for _, v in p.STATS.values())
    assert "CheckStat(Myself,-12,ARMORCLASS)" in r
