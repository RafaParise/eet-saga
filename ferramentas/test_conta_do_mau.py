"""P331: a conta do que a saga paga a cada conduta"""
import conta_do_mau as c
import portas_do_mau as pm

XPS = c.tabela_xp("2DA V1.0\n-1\n COMMENT 0 1\nMISSAO texto P_600 -1\nCADA texto 700 -1\nNADA texto -1 -1\n")


def g(texto):
    return pm.ler(texto.splitlines())


def corre(txt, conduta, preco=lambda n: 0):
    x = g(txt)
    p = pm.PERFIS[c.CONDUTAS[conduta]]
    pode = lambda cond: pm.pode(cond, p, {})  # noqa: E731
    return c.conversa(x, [k for k, v in x.items() if v[0] and pode(v[0])], pode, conduta, XPS, preco)


ESCOLHA = '''a.dlg f0 IF True() DIZ o que fara?
a.dlg f0 r1 IF  RESP poupo FAZ ReputationInc(1) AddexperienceParty(6000) VAI FIM
a.dlg f0 r2 IF  RESP extorquo FAZ ReputationInc(-1) GivePartyGold(300) VAI FIM
'''


def test_tabela_de_experiencia_da_equipe_e_por_pessoa():
    assert XPS == {"missao": 100, "cada": 700}
    assert c.paga('AddXP2DA("Missao") GiveItemCreate("X",Player1,1,0,0)', XPS) == (100, 0, ("x",))


def test_cada_conduta_pega_o_seu_lado_e_o_neutro_o_que_paga_mais():
    assert corre(ESCOLHA, "bom") == [(1000, 0, ())]
    assert corre(ESCOLHA, "mau") == [(0, 300, ())]
    assert corre(ESCOLHA, "neutro") == [(1000, 0, ())]


def test_o_mau_aceita_o_que_so_tem_um_lado_e_o_bom_recusa_o_mal_sem_troca():
    so_bem = "a.dlg f0 IF True() DIZ obrigado\na.dlg f0 r1 IF  RESP tome FAZ ReputationInc(1) GivePartyGold(50) VAI FIM\n"
    assert corre(so_bem, "mau") == corre(so_bem, "bom") == [(0, 50, ())]
    so_mal = so_bem.replace("Inc(1)", "Inc(-1)")
    assert corre(so_mal, "mau") == [(0, 50, ())] and corre(so_mal, "bom") == []


def test_o_lado_pode_estar_falas_adiante():
    longe = '''a.dlg f0 IF True() DIZ e entao?
a.dlg f0 r1 IF  RESP ajudo FAZ GivePartyGold(10) VAI a f1
a.dlg f0 r2 IF  RESP ameaco FAZ  VAI a f2
a.dlg f1 IF  DIZ bom
a.dlg f1 r1 IF  RESP fim FAZ ReputationInc(1) VAI FIM
a.dlg f2 IF  DIZ mau
a.dlg f2 r1 IF  RESP fim FAZ ReputationInc(-2) GivePartyGold(5) VAI FIM
'''
    assert corre(longe, "mau") == [(0, 5, ())] and corre(longe, "neutro") == [(0, 10, ())]


def test_pagamento_recusado_ou_ja_recebido_nao_volta_por_outra_entrada():
    duas = ESCOLHA + ESCOLHA.replace("f0", "f1")
    for conduta in c.CONDUTAS:
        assert corre(duas, conduta) == corre(ESCOLHA, conduta), conduta


def test_conversa_em_circulo_acaba_e_paga_uma_vez():
    roda = "a.dlg f0 IF True() DIZ oi\na.dlg f0 r1 IF  RESP mais FAZ GivePartyGold(7) VAI a f1\na.dlg f1 IF  DIZ e?\na.dlg f1 r1 IF  RESP volta FAZ  VAI a f0\na.dlg f1 r2 IF  RESP fim FAZ GivePartyGold(9) VAI FIM\n"
    assert sorted(corre(roda, "neutro")) == [(0, 7, ()), (0, 9, ())]


def test_o_preco_do_item_decide_o_caminho():
    itens = 'a.dlg f0 IF True() DIZ escolha\na.dlg f0 r1 IF  RESP a FAZ GiveItem("BARATO",Player1) VAI FIM\na.dlg f0 r2 IF  RESP b FAZ GiveItem("CARO",Player1) VAI FIM\n'
    assert corre(itens, "neutro", {"barato": 5, "caro": 900}.get) == [(0, 0, ("caro",))]


def test_soma_por_jogo_e_quem_fica_atras():
    contas = {"bom": {"a": [(1000, 0, ("x",))]}, "neutro": {}, "mau": {"a": [(960, 0, ())], "z": [(0, 40, ())]}}
    t = c.somar(contas, {"a": "BG1"}, {"x": 100})
    assert t["BG1"]["bom"] == [1000, 0, 100, 1] and t[c.SEM]["mau"] == [0, 40, 0, 0]
    ruins, todos = c.atras(t)
    assert [(j, m) for j, m, _ in ruins] == [("BG1", "ouro e itens"), ("a saga inteira", "ouro e itens")] and todos["mau"] == [960, 40, 0, 0]


def test_preco_da_loja_pela_reputacao():
    assert c.precos_da_loja("2DA V1.0\n1000\n " + " ".join(map(str, range(1, 21))) + "\n1 " + " ".join(str(200 - 5 * i) for i in range(20)) + "\n") == {"bom": 115, "neutro": 155, "mau": 200}


def test_so_a_soma_e_o_preco_da_loja_reprovam():
    boa = {"bom": 80, "neutro": 100, "mau": 65}
    assert not c.reprova([("BG1", "experiencia", .5)], boa) and not c.reprova([], boa)
    assert c.reprova([(c.TUDO, "experiencia", .5)], boa) and c.reprova([], boa | {"mau": 1000}) and c.reprova([], {})
