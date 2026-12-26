import provar_foruns as f


def test_julgar():
    assert f.julgar({"barril": ["mata", "tela de morte"], "licenca": ["licenca 0", "licenca 2", "fim"]}) == [(True, f.julgar({"barril": []})[0][1]), (True, "licenca: aberta no BG1, recuperada, e fechada so em Athkatla (lido: [0, 2])")]
    assert f.julgar({"vigia": ["mata", "ERRO nao veio no log"]})[0][0] is False
    assert f.julgar({"vigia": ["ERRO nao veio no log"]})[0][0] is None
    assert f.julgar({"licenca": ["licenca 2", "fim"]})[0][0] is False
