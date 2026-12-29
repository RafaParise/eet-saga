import provar_busca as b

CERTO = {q: (set(), quer) for q, (_, quer) in b.QUEM.items()}


def test_certo_errado_e_sem_prova():
    assert b.comparar(CERTO)[0] == 0
    assert b.comparar({**CERTO, "monge": (set(), {*b.MECANICAS, *b.MAGICAS})})[0] == 1  # como o motor faz sozinho
    assert b.comparar({**CERTO, "xama": (set(), set())})[0] == 1
    assert b.comparar({**CERTO, "ladrao": None})[0] == 2 and b.comparar({**CERTO, "ladrao": ({"firetrap"}, set())})[0] == 2
