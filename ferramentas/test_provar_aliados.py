"""provar_aliados.py sem jogo: a regra aceita a partida certa e acusa cada desvio."""
from collections import Counter

import provar_aliados as p


def partida():
    """oito vezes certas (2 a 5 ursos; um maior, ou 2 ou 3 comuns; um anciao), tudo some, e a equipe com cinco"""
    soma, ss = Counter(), []
    for k in range(p.VEZES):
        soma = soma + Counter({("uvmpber", False): 2 + k % 4, (("uvmear20", "uvmwat16")[k % 2], False): (1, 2 + k // 4)[k % 2], ("uvmwat24", False): 1})
        ss.append(soma)
    return [*ss, Counter(), Counter({("uvmear24", True): 1, ("uvmwat16", True): 2, ("uvmwrg", True): 2})]


def erradas(ss):
    return [t for ok, t in p.julgar(ss) if ok is not True]


def test_a_partida_certa_passa():
    assert erradas(partida()) == [] and len(p.julgar(partida())) == 3 * p.VEZES + 4


def test_cada_desvio_reprova():
    for onde, mais in ((0, {("uvmpber", False): 4}), (3, {("uvmwrg", False): 2}), (2, {("uvmear24", False): 1}), (1, {("uvmear20", False): 1}), (p.VEZES, {("uvmcber", False): 1}),
                       (p.VEZES + 1, {("uvmwrg", True): 1}), (p.VEZES + 1, {("uvmwrg", True): -1}), (p.VEZES + 1, {("uvmear24", False): 1})):
        ss = partida()
        for k in range(onde, p.VEZES if onde < p.VEZES else onde + 1):
            ss[k] = Counter(ss[k])
            ss[k].update(mais)
        assert erradas(ss), (onde, mais)


def test_quem_nao_veio_e_sem_prova():
    vazia = [Counter()] * p.SAVES
    assert any(ok is None for ok, _ in p.julgar(vazia))


def test_sempre_o_mesmo_numero_reprova():
    ss = partida()
    for k in range(p.VEZES):
        ss[k] = Counter({("uvmpber", False): 2 * (k + 1), ("uvmear20", False): k + 1, ("uvmear24", False): k + 1})
    assert len(erradas(ss)) == 2


def test_nenhum_save_se_perde():
    """o jogo guarda quatro: entre uma recolhida e outra nunca nascem mais que isso (29/12/2026: sobraram 4 de 10)"""
    corte = [-1, *p.RECOLHE, p.SAVES - 1]
    assert max(b - a for a, b in zip(corte, corte[1:])) <= 4
