import provar_gatilho_do_familiar as g


def test_o_ponto_cai_dentro_mesmo_numa_regiao_em_l():
    ele = [(0, 0), (100, 0), (100, 20), (20, 20), (20, 100), (0, 100)]
    assert g.dentro(g.meio(ele), ele) and not g.dentro((60, 60), ele)
    assert g.borda(g.meio(ele), ele) >= 9  # e folgado: o braco tem 20 de largura


def test_julga_presa_so_com_o_controle_e_a_pisada_antes():
    assert g.julgar(["chegou 0", "depois-do-heroi 1", "fim"], None)[0] == 0
    assert g.julgar(["chegou 0", "depois-dele 0", "depois-do-heroi 1", "fim"], "FAMILIAR")[0] == 0
    assert g.julgar(["chegou 0", "depois-dele 0", "depois-do-heroi 0", "fim"], "FAMILIAR")[0] == 1
    for ruim in (["chegou 0", "depois-do-heroi 1", "fim"], ["chegou 1", "depois-dele 1", "depois-do-heroi 1", "fim"], ["chegou 0", "depois-dele 1", "depois-do-heroi 1", "fim"], ["chegou 0", "depois-dele 0"]):
        assert g.julgar(ruim, "FAMILIAR")[0] == 2
