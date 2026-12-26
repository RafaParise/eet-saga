import provar_diario_saga as t

S = lambda *refs, nota="oi": {"diario": {**{r: (1, 0, None) for r in refs}, 3000001: (0, 0, nota)}, "mapa": {}}  # noqa: E731


def test_perda_em_qualquer_parada_reprova_e_diz_onde():
    sem, ruim = t.julgar([("a", S(1, 2)), ("b", S(1)), ("c", S(1))], [1, 2])
    assert not sem and len(ruim) == 1 and ruim[0].startswith("ate b: ")


def test_nada_perdido():
    assert t.julgar([("a", S(1, 2)), ("b", S(1, 2, 3))], [1, 2]) == (False, [])


def test_sem_save_ou_sem_marca_nao_e_resultado():
    assert t.julgar([("a", S(1)), ("b", None)], [1])[0]
    assert t.julgar([("a", S(1)), ("b", S(1))], [1, 2])[0]
    assert t.julgar([("a", S(1, nota=None)), ("b", S(1))], [1])[0]
