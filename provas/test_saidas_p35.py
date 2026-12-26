"""saidas_p35.py sem jogo: cada regra com um caso que passa e um que tem de reprovar"""
import json

import saidas_p35 as s

LIM = {"UNHAPPY_ANGRY_BOUNDARY": -160}


def saida(porta=("Global(\"A\",\"GLOBAL\",1)",), cond="", acoes="LeaveParty() EscapeArea()"):
    return dict(dlg="x", fala=1, resp=0, quem="", classe="vai-embora", gatilho="", cond=cond, acoes=acoes, porta=list(porta), raiz=[], de=[], texto="")


def julga(x, r, blocos=()):
    return s.julgar([x], r, -160, LIM, lambda n: list(blocos))


def test_reputacao_so_fecha_quando_a_tabela_nao_chega_la():
    x = saida(["HappinessLT(Myself,-290)"])
    assert s.fechada(x, -160, LIM) and not s.fechada(x, -300, LIM)
    assert s.fechada(saida(["HappinessLT(Myself,UNHAPPY_ANGRY_BOUNDARY)"]), -160, LIM)
    assert not s.fechada(saida(["!HappinessLT(Myself,-290)"]), -160, LIM)
    assert not s.fechada(saida(["HappinessLT(Myself,-290)", 'InParty("Minsc")']), -160, LIM)  # outra porta aberta


def test_porta_e_resposta_desligadas():
    assert s.fechada(saida(["False()"]), -160, LIM) and s.fechada(saida([]), -160, LIM) and s.fechada(saida(cond="False() XPLT(Player1,1)"), -160, LIM)
    assert not s.fechada(saida(["!False()"]), -160, LIM)


def test_caminho_nao_passa_por_resposta_desligada():
    d = {"a": [("True()", [("False()", "", "a", 1), ("", "", "a", 2)], 0), ("", [], 0), ("", [], 0)]}
    c = s.entradas(d)
    assert s.raizes(d, c, ("a", 1)) == [] and s.raizes(d, c, ("a", 2)) == [("a", 0)]


def test_volta_so_vale_com_roteiro_ligado_e_a_mesma_saida():
    x = saida()
    r = {"x:1": dict(resposta="volta", por="", marcas=[s.marca(x["acoes"])], prova=["ar", "MoveGlobal(Zé,AR1"])}
    bom, morto = (["Global(1)"], ["MoveGlobal(Zé,AR1)"]), (["False()", "Global(1)"], ["MoveGlobal(Zé,AR1)"])
    assert not julga(x, r, [bom])[0][0][3]
    assert julga(x, r, [morto])[0][0][3] and julga(x, r)[0][0][3]
    assert "mudou" in julga(saida(acoes="LeaveParty() EscapeArea() X()"), r, [bom])[0][0][3]
    assert julga(x, {})[0][0][3] == "sem resposta" and julga(saida([]), r)[1] == ["x:1"]


def test_conserto_tem_de_achar_a_acao():
    x = saida()
    r = {"x:1": dict(resposta="conserto", por="", onde="", marcas=[s.marca(x["acoes"])], conserta=[dict(antes="EscapeArea()")])}
    assert not julga(x, r)[0][0][3]
    r["x:1"]["conserta"] = [dict(antes="EscapeAreaDestroy(5)")]
    assert julga(x, r)[0][0][3]
    del r["x:1"]["conserta"]
    assert julga(x, r)[0][0][3]


def test_respostas_gravadas():
    r = json.loads(s.RESPOSTAS.read_text(encoding="utf-8"))
    assert all(x["por"] and x["marcas"] and x["resposta"] in {**s.RESPOSTAS_CERTAS, **s.FALTA} for x in r.values())
    assert all("prova" in x for x in r.values() if x["resposta"] == "volta") and all("onde" in x for x in r.values() if x["resposta"] in s.FALTA)


def test_saida_consertada_conta_como_certa():
    x = saida()
    c = dict(antes="EscapeArea()", depois='SetGlobal("KickedOut","LOCALS",1)\nEscapeAreaMove("AR1",1,2,S)')
    r = {"x:1": dict(resposta="conserto", por="", onde="", marcas=[s.marca(x["acoes"])], conserta=[c])}

    def julga_com(acoes, xs=()):
        d = {"x": [("", [], 0), ("", [("", acoes, "", 0)], 0)]}
        return s.julgar(list(xs), r, -160, LIM, lambda n: [], d)
    js, sobra = julga_com("LeaveParty()\r\n" + c["depois"])
    assert [(j[1], j[3]) for j in js] == [("consertada", "")] and not sobra
    assert julga_com("LeaveParty()\r\n" + c["depois"].replace("\n", " "))[0][0][3] == s.LINHA_DUPLA
    assert julga_com(x["acoes"], [x])[0][0][1] == "conserto"  # pendente continua pendente
    d = {"x": [("", [("", "LeaveParty()\r\n" + c["depois"], "", 0)], 0), ("", [("", x["acoes"], "", 0)], 0)]}  # outra fala ja leva ao lugar; esta nao
    assert s.julgar([x], r, -160, LIM, lambda n: [], d)[0][0][1] == "conserto"
    assert julga_com("LeaveParty()")[1] == ["x:1"]  # sumiu a acao toda: nao e conserto


def test_com_a_eet_so_vale_se_leva_a_um_lugar():
    r = {"x:0": dict(resposta="eet", por="", marcas=["0"])}
    def f(a):
        return s.consertada("x:0", r["x:0"], {"x": [("", [("", a, "", 0)], 0)]})
    assert f('LeaveParty()\nEscapeAreaMove("AR1",1,2,S)') == "" and f("LeaveParty()\nEscapeArea()") is None and f("X()") is None


def test_despedida_de_quem_ja_saiu_da_equipe():
    def f(acoes, espera=True):
        return [x["classe"] for x in s.saidas("x", [("", [("", acoes, "", 0)], 0)], lambda a: "espera", espera)]
    assert f('SetGlobal("A","GLOBAL",1)\nEscapeArea()') == ["fora"] and f("EscapeAreaDestroy(5)") == ["fora"]
    assert not f("EscapeArea()", False) and not f('EscapeAreaMove("AR1",1,2,S)') and not f('ActionOverride("Zé",EscapeArea())')


def test_resposta_que_so_aparece_infeliz_esta_fechada():
    assert s.fechada(saida(cond="HappinessLT(Myself,-299)"), -160, LIM) and not s.fechada(saida(cond="HappinessLT(Myself,0)"), -160, LIM)


def test_lugar_sem_posicao_e_sumico():
    def f(acoes):
        return [x["classe"] for x in s.saidas("k", [("", [("", acoes, "", 0)], 0)], lambda a: "lugar", True)]
    assert f('EscapeAreaMove("AR0602",-1,-1,N)') == ["fora"] == f('LeaveParty() EscapeAreaMove("AR0602",-1,-1,N)')
    assert f('EscapeAreaMove("AR0903",644,501,S)') == []


def test_roteiro_posto_antes_do_leaveparty_ainda_e_o_conserto():
    antes = 'SetGlobal("A","GLOBAL",1)\nLeaveParty()\nEscapeArea()\nActionOverride("Edwin",LeaveParty())'
    r = dict(resposta="conserto", por="", marcas=[s.marca(antes)], conserta=[dict(antes="EscapeArea()", depois='EscapeAreaMove("AR0406",1,2,S)')])
    feita = antes.replace("EscapeArea()", 'EscapeAreaMove("AR0406",1,2,S)')
    cedo = feita.replace("\nLeaveParty", '\nChangeAIScript("",DEFAULT)\nLeaveParty').replace("ActionOverride", 'ActionOverride("Edwin",ChangeAIScript("",DEFAULT))\nActionOverride')
    def c(a):
        return s.consertada("x:0", r, {"x": [("", [("", a, "", 0)], 0)]})
    assert c(feita) == "" == c(cedo) and c(cedo.replace("GLOBAL", "LOCALS")) is None and c(antes) is None


def test_primeiro_encontro_e_quem_pode_entrar_sem_ter_saido():
    e = lambda *a: [("", [("", x, "", 0) for x in a], 0)]  # noqa: E731
    d = {"tiax": e("JoinParty()"), "tiaxp": e("JoinParty()"), "koch": e('ActionOverride("Skie",JoinParty())'), "loja": e("EscapeArea()")}
    assert s.de_encontro(d, {"tiaxp"}) == {"tiax"}
