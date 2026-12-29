import provar_a_vista as b


def registro(sim):
    return "\n".join(f"esconde {i} 200 {int(k < sim[n])} {n}" for i, n in enumerate(b.QUEM) for k in range(b.MINIMO))


CERTO = {n: 3 if pode else 0 for n, (*_, pode) in b.QUEM.items()}


def test_certo_errado_e_sem_prova():
    assert b.comparar(registro(CERTO))[0] == 0
    assert b.comparar(registro({**CERTO, "ASSASSINO12": 1}))[0] == 1  # ninguem olhava, ou o nivel nao e cobrado
    assert b.comparar(registro({**CERTO, "PATRULHA17": 0}))[0] == 1
    assert b.comparar("entrou 0 4 0 -\n")[0] == 2
