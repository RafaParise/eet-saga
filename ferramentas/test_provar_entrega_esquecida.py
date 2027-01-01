import provar_entrega_esquecida as e


def test_julga_pelo_que_a_partida_disse():
    base = ["pedido na fila 1", "tela lista"]
    assert e.julgar([*base, "depois fila 0 entregue 0", "fim"]) == 0
    assert e.julgar([*base, "depois fila 0 entregue 1", "fim"]) == 1
    assert e.julgar([*base, "depois fila 1 entregue 0", "fim"]) == 2  # a fila nem andou: nao prova nada
    assert e.julgar(["pedido na fila 1", "depois fila 0 entregue 0", "fim"]) == 2  # nunca saiu do jogo
    assert e.julgar([*base, "depois fila 0 entregue 0"]) == 2


def test_o_perfil_da_prova_diz_qual_foi_o_ultimo_save():
    """01/01/2027: sem a chave o Continuar fica apagado, e a prova clicava num botao que nao responde"""
    assert f"Game Options/Last Save={e.p.BASE.name}" in e.INI and all(x.startswith("Game Options/Last Save") for x in e.INI)


def test_a_partida_espera_mais_do_que_as_fases_levam():
    """01/01/2027: o Continuar conferia aos 80 s e a partida desistia aos 68 (45 s e o limite do passo `log`)"""
    for caso, fases in e.CASOS.items():
        espera = 45 + sum(float(x.split(":")[1]) for x in e.PASSOS[caso].split() if x.startswith("espera:"))
        assert espera >= sum(ms for ms, _ in fases[1:]) / 1000 + 5, caso
