import struct

import pytest
import provar_irenicus as i

BCS = b'SC\nCR\nCO\nTR\n16407 2 0 0 0 "" "" OB\n0 0 0 0 0 0 0 0 0 0 0 0 1 ""OB\nTR\nCO\nRS\nRE\n100AC\nRE\nRS\nCR\nSC\n'


def test_alarga_so_o_numero_da_vida():
    novo = i.alargar(BCS)
    assert novo == BCS.replace(b"16407 2 0", b"16407 8 0")
    with pytest.raises(ValueError):
        i.alargar(novo)


def test_golpe_que_nao_chama_o_fim_reprova_e_controle_ruim_nao_prova_nada():
    # 1 acerto e a vida baixou: conta. Dois acertos, nenhum acerto ou vida que nao baixou: nao conta
    d = i.ler(["golpe 0 1 1 1 900", "golpe 1 1 0 1 3500", "golpe 2 1.0 1.0 0 80", "golpe 3 0 0 0 9000", "golpe 4 2 0 1 3500", "golpe 5 1 0 0 3500", "fase 3"])
    assert d == {0: True, 1: False, 2: True}
    nao = {"conserto": dict.fromkeys(range(i.CEDO), False)}
    bom = dict.fromkeys(range(3), True)
    assert i.julgar({"como-esta": d, "conserto": bom}, 3, nao)[0] == 1
    assert i.julgar({"como-esta": bom, "conserto": bom}, 3, nao)[0] == 0
    assert i.julgar({"como-esta": bom, "conserto": d}, 3, nao)[0] == 2
    assert i.julgar({"como-esta": {0: True}, "conserto": bom}, 3, nao)[0] == 2


def test_fim_que_sai_cedo_demais_nao_passa_e_controle_vazio_tambem_nao():
    bom, cedo = dict.fromkeys(range(3), True), {"conserto": {0: True, 1: False, 2: False, 3: False}}
    assert i.julgar({"como-esta": bom, "conserto": bom}, 3, cedo)[0] == 2
    assert i.julgar({"como-esta": bom, "conserto": bom}, 3, {"conserto": {}})[0] == 2
    assert i.ler(["golpe 0 1 1 1 9", "cedo 0 0 0 1 3500", "cedo 1 0 1 1 200", "cedo 2 0 0 0 3500"], "cedo") == {0: False, 1: True}


def test_cada_golpe_cai_num_instante_diferente():
    f = i.fases(4, [(1, 2), (3, 4)])
    assert len({ms for ms, x in f if "ChangeEnemyAlly" in x}) == 4 + i.CEDO and sum('CreateCreature("hellslay"' in x for _, x in f) == 4 and sum('CreateCreature("uvferi"' in x for _, x in f) == i.CEDO and sum("AttackReevaluate" in x for _, x in f) == 4


def test_a_equipe_sai_do_lugar():
    """26/12: o uvC so existe depois do primeiro uvA; a prova comecava por ele, falhava na troca de area e batia no lugar errado"""
    x = i.fases(1, [(1, 2), (3, 4)])[0][1]
    assert 0 <= x.index("uvA(") < x.index("uvC:MoveToArea('BG2700')")


def test_a_arma_conta_o_acerto_e_tira_vida_por_efeito():
    molde = bytearray(0x72 + 56 + 48)
    struct.pack_into("<IHIHH", molde, 0x64, 0x72, 1, 0x72 + 56, 0, 1)
    b = i.arma(bytes(molde), 205)
    ops = [struct.unpack_from("<HBBii", b, 0x72 + 56 + 48 * k) for k in range(3)]
    # a espada do jogo ganhou um segundo modo (01/01/2027): a arma da prova fica so com o primeiro
    dois = bytearray(0x72 + 112 + 48)
    struct.pack_into("<IHIHH", dois, 0x64, 0x72, 2, 0x72 + 112, 0, 1)
    assert i.arma(bytes(dois), 205) == b and struct.unpack_from("<HI", b, 0x68) == (1, 0x72 + 56)
    assert len(b) == 0x72 + 56 + 48 * 3 and [(o[0], o[3]) for o in ops] == [(1, 2), (265, 1), (12, 205)] and ops[2][4] == i.VENENO


def test_o_medidor_fica_fora_de_quem_se_prova():
    """26/12: 16 combates com acerto e nenhum fim, com e sem conserto: a arma acertava e a vida nao baixava. Quem diz que baixou e um observador; dentro do Irenicus a medida podia ser a causa da falha"""
    m = i.medidor(BCS)
    assert m.count(b'16407 30 0 0 0 "" "" OB\n0 0 0 0 0 0 0 0 0 0 0 0 "hellslay"OB') == 1 and m.count(b'"GLOBALUVBAIXO"') == 2
    c = i.observador(bytes(range(256)) * 3)
    assert len(c) == 768 and c[0x248:0x250] == b"uvmede\0\0" and c[0x280:0x286] == b"uvolho" and c[0x250:0x254] == b"None"
    f = [x for _, x in i.fases(4, [(1, 2), (3, 4), (5, 6)])]
    assert sum('CreateCreature("uvolho",[5.6]' in x for x in f) == 1 and not any("ChangeAIScript" in x for x in f)


def test_o_do_controle_so_muda_a_vida_e_a_constituicao():
    cre = bytearray(0x300)
    struct.pack_into("<HH", cre, 0x24, i.VIDA, i.VIDA)
    b = i.ferido(bytes(cre))
    assert struct.unpack_from("<HH", b, 0x24) == (i.FERIDO, i.FERIDO) and [k for k in range(len(b)) if b[k] != cre[k]] == [0x24, 0x26, 0x23D] and b[0x23D] == 10 and i.JANELA < i.FERIDO < i.BAIXO
    with pytest.raises(ValueError):
        i.ferido(bytes(0x300))
