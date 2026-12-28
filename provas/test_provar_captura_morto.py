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


def dois(coran, uvt4, fica=(0, 0)):
    return {"mortos": {"CORAN": coran, "UVT4": uvt4}, "chao": {"AR0602": {"itens": 9, "CORAN": 0, "UVT4": 0}, "BG2600": {"itens": 3, "CORAN": fica[0], "UVT4": fica[1]}}}


ANTES = {"mortos": {"CORAN": (False, "BG2600", 3, 0), "UVT4": (True, "BG2600", 2, 0)}, "chao": {"BG2600": {"itens": 30, "CORAN": 1, "UVT4": 1}}}


def test_iguais_passa_e_cada_diferenca_reprova():
    fora = (False, "", 128, 0)
    assert m.comparar(ANTES, dois(fora, fora)) == []
    assert m.comparar(ANTES, dois((False, "AR0602", 3, 0), fora))
    assert m.comparar(ANTES, dois(fora, fora, (0, 1)))


def test_sem_mortos_ou_sem_chegar_nao_prova():
    fora = (False, "", 128, 0)
    assert m.comparar({**ANTES, "mortos": {}}, dois(fora, fora))[0].startswith("SEM PROVA")
    assert m.comparar(ANTES, ANTES)[0].startswith("SEM PROVA")


def test_pilhas_uma_vez_e_no_lugar():
    def z(**onde):
        return {"chao": {n: {"itens": 5, **{q: x[i] for i, q in enumerate(m.MARCA)}} for n, x in onde.items()}}
    assert m.pilhas(z(AR0700=(1, 1), BG2600=(0, 0))) == []
    assert len(m.pilhas(z(BG2600=(0, 0)))) == 2  # como hoje: sumiram
    assert len(m.pilhas(z(AR0700=(1, 0), BG2600=(0, 1)))) == 1  # uma ficou para tras
    assert len(m.pilhas(z(AR0700=(1, 1), BG2600=(1, 0)))) == 1  # dobrada
    assert len(m.pilhas(z(AR0700=(2, 1)))) == 1
