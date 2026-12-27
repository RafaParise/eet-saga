"""provar_captura_morto: a partida e a da EET, com uma morte a mais, na hora certa"""
import provar_captura_morto as m


def test_a_morte_entra_antes_do_save_e_da_passagem_sem_mudar_os_numeros():
    antes, agora = m.originais(), m.fases()
    assert len(antes) == len(agora)
    onde = lambda q, fs: next(i for i, x in enumerate(fs) if q in x[2])  # noqa: E731
    assert onde('Kill("CORAN")', agora) < onde("SaveGame", agora) < onde("K#TELBGT", agora)
    assert [x[2] for x in agora if "Kill" not in x[2]] == [x[2] for x in antes if "uvQuem('dois')" not in x[2]]


def test_sem_pasta_nao_joga():
    assert m.main([]) == 2
