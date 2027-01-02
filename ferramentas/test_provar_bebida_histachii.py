"""python3 -m pytest -q test_provar_bebida_histachii.py"""
import provar_bebida_histachii as b

BOM = ["comeca", "chegou 5", "raiz 6", "bebida 7", "troca 8", "depois 8", "fim"]


def test_missao_que_anda_passa():
    assert b.julgar(BOM, b.PASSOS)[0] == 0
    assert b.julgar(["chegou 5", "depois 5", "fim"], [])[0] == 0


def test_parada_diz_onde():
    s, t = b.julgar(["chegou 5", "raiz 5", "bebida 5", "troca 5", "depois 5", "fim"], b.PASSOS)
    assert s == 1 and "'raiz'" in t


def test_controle_que_anda_sozinho_reprova():
    assert b.julgar(["chegou 5", "depois 6", "fim"], [])[0] == 1


def test_sem_fim_ou_sem_chegar_nao_e_prova():
    assert b.julgar(BOM[:-1], b.PASSOS)[0] == 2
    assert b.julgar(["chegou 0", "fim"], [])[0] == 2


def test_a_raiz_comum_sai_da_mesa_antes_de_a_outra_entrar():
    """o roteiro da mesa so anda de 5 para 6 sem a z6genmr dentro, e ela nasce la"""
    acoes = b.PASSOS[0][1]
    tira = next(i for i, x in enumerate(acoes) if 'DestroyItem("z6genmr")' in x)
    assert tira < next(i for i, x in enumerate(acoes) if 'CreateItem("z6genmm"' in x)


def test_missao_que_anda_na_segunda_volta_do_roteiro_passa():
    """a partida de 02/01/2027 na _prova-final-s: 7 so apareceu depois da primeira leitura da bebida"""
    assert b.julgar(["chegou 5", "raiz 6", "bebida 6", "bebida 7", "troca 7", "troca 8", "depois 8", "fim"], b.PASSOS)[0] == 0
    assert b.julgar(["chegou 5", "raiz 6", "bebida 7", "troca 7", "troca 7", "depois 7", "fim"], b.PASSOS)[0] == 1


def test_cada_passo_e_o_controle_esperam_trinta_segundos():
    for passos, nomes in ((b.PASSOS, ["raiz", "bebida", "troca", "depois"]), ([], ["depois"])):
        f = b.fases(passos)
        assert all(sum(ms for ms, x in f if f"'{n} '" in x) == 30000 for n in nomes)
