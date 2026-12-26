import pytest
import provar_irenicus as i

BCS = b'SC\nCR\nCO\nTR\n16407 2 0 0 0 "" "" OB\n0 0 0 0 0 0 0 0 0 0 0 0 1 ""OB\nTR\nCO\nRS\nRE\n100AC\nRE\nRS\nCR\nSC\n'


def test_alarga_so_o_numero_da_vida():
    novo = i.alargar(BCS)
    assert novo == BCS.replace(b"16407 2 0", b"16407 8 0")
    with pytest.raises(ValueError):
        i.alargar(novo)


def test_golpe_que_nao_chama_o_fim_reprova_e_controle_ruim_nao_prova_nada():
    d = i.ler(["golpe 0 1", "golpe 1 0", "golpe 2 1.0", "fase 3"])
    assert d == {0: True, 1: False, 2: True}
    nao = {"conserto": dict.fromkeys(range(i.CEDO), False)}
    bom = dict.fromkeys(range(3), True)
    assert i.julgar({"como-esta": d, "conserto": bom}, 3, nao)[0] == 1
    assert i.julgar({"como-esta": bom, "conserto": bom}, 3, nao)[0] == 0
    assert i.julgar({"como-esta": bom, "conserto": d}, 3, nao)[0] == 2
    assert i.julgar({"como-esta": {0: True}, "conserto": bom}, 3, nao)[0] == 2


def test_fim_que_sai_cedo_demais_nao_passa():
    bom, cedo = dict.fromkeys(range(3), True), {"conserto": {0: True, 1: False, 2: False, 3: False}}
    assert i.julgar({"como-esta": bom, "conserto": bom}, 3, cedo)[0] == 2
    assert i.ler(["golpe 0 1", "cedo 0 0"], "cedo") == {0: False}


def test_cada_golpe_cai_num_instante_diferente():
    f = i.fases(4, [(1, 2), (3, 4)])
    assert len({ms for ms, x in f if "ChangeEnemyAlly" in x}) == 4 + i.CEDO and sum(",5000,SLASHING" in x for _, x in f) == 4 and sum(",205,SLASHING" in x for _, x in f) == i.CEDO


def test_a_equipe_sai_do_lugar():
    """26/12: o uvC so existe depois do primeiro uvA; a prova comecava por ele, falhava na troca de area e batia no lugar errado"""
    x = i.fases(1, [(1, 2), (3, 4)])[0][1]
    assert 0 <= x.index("uvA(") < x.index("uvC:MoveToArea('BG2700')")
