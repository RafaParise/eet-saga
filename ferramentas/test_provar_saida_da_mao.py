"""provar_saida_da_mao.py sem abrir o jogo: o que cada leitura quer dizer"""
import provar_saida_da_mao as v


def test_a_segunda_leitura_e_a_que_vale_e_sem_fim_nao_ha_prova():
    x = ["comeca", "conta 2", "aberta 0", "conta 2", "aberta 1"]
    assert v.julgar([*x, "fim"]) == (2, 1) and v.julgar(x) is None and v.julgar(["fim"]) is None


def test_veredito():
    bom = {"vivo": (0, 0), "uma-vez": (1, 1), "duas-vezes": (2, 1)}
    assert v.veredito(bom)[0] == 0
    assert v.veredito({**bom, "duas-vezes": (2, 0)})[0] == 1
    assert v.veredito({**bom, "vivo": (0, 1)})[0] == 1
    assert v.veredito({**bom, "uma-vez": (1, 0)})[0] == 2  # o controle: uma morte sempre abriu
    assert v.veredito({**bom, "duas-vezes": (3, 1)})[0] == 2 and v.veredito({**bom, "vivo": None})[0] == 2


def test_a_conta_vem_antes_de_entrar_na_area():
    t = [x for _, x in v.fases(2)]
    assert next(i for i, x in enumerate(t) if v.CONTA in x and "SetGlobal" in x) < next(i for i, x in enumerate(t) if "MoveToArea" in x)
