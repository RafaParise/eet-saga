import regras_na_final as r

BOA = "igual     | regra {} | livro: 1 | jogo: 1\n"


def mesa(*mais, n=12):
    return "".join(BOA.format(i) for i in range(n)) + "\n".join(mais)


def test_tudo_igual_passa():
    assert r.julgar(mesa(), "combate")[0] == 0


def test_diferenca_aceita_passa_com_o_motivo():
    s, m = r.julgar(mesa("DIFERENTE | alvo atordoado | livro: +4 | jogo: 48 de 48"), "combate")
    assert s == 0 and "sem jogada" in m[0]


def test_diferenca_nova_reprova_e_vence_a_falta():
    s, m = r.julgar(mesa("DIFERENTE | duas armas, mao segunda | livro: -4 | jogo: -7", "SEM MEDIDA | outra | livro: 1 | jogo: None"), "combate")
    assert s == 1 and "duas armas" in m[0]


def test_sem_medida_e_saida_vazia_sao_falta():
    assert r.julgar(mesa("SEM MEDIDA | x | livro: 1 | jogo: None"), "combate")[0] == 2
    assert r.julgar("", "vida")[0] == 2
