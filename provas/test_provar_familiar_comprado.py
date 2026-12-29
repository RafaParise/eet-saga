import provar_familiar_comprado as f


def test_certo_e_os_quatro_defeitos():
    antes, meio, fim = (400000, 0, set()), (390000, 8, set()), (390000, 7, {"spwi123"})
    assert f.comparar([antes, meio, fim], "spwi123")[0] == 0
    assert f.comparar([antes, (390000, 7, set()), (390000, 6, {"spwi123"})], "spwi123")[0] == 1  # uma loja nao vendeu
    assert f.comparar([antes, (400000, 8, set()), fim], "spwi123")[0] == 1
    assert f.comparar([antes, meio, (390000, 7, set())], "spwi123")[0] == 1
    assert f.comparar([antes, meio, (390000, 8, {"spwi123"})], "spwi123")[0] == 1


def test_sem_prova():
    assert f.comparar([], "spwi123")[0] == 2
    assert f.comparar([(1, 0, {"spwi123"})] * 3, "spwi123")[0] == 2


def test_uma_loja_por_jogo_e_foto_de_cada():
    assert len(set(f.LOJAS.values())) == 8
    assert all(f"foto:{s}-comprou" in f.passos() for s in f.LOJAS)
