"""falas_sorteadas.py: sorteio, o que cada fala alcanca, classe e quem repete o registro alheio; conversa de mentira, sem o jogo"""
import falas_sorteadas as f

TXT = {1: "Ola.", 2: "Va embora.", 3: "[SOM1] ola.", 4: "Ouvi falar de ouro.", 90: "Ouro na mina", 91: "Ouro na mina", 92: "Lobos na mata"}
txt = lambda i: TXT.get(i, "")  # noqa: E731
fim = (0, 0, "", "", None, 0)


def conversa(*falas, solta=False):
    """uma resposta por fala; fala = (numero do texto, condicao, resposta)"""
    es = [(i, 1, c) for i, (_, c, _) in enumerate(falas)] + ([(len(falas), 1, "True()")] if solta else [])
    return es, [r for *_, r in falas] + [fim], [t for t, *_ in falas] + [2]


def um(*falas, **k):
    return f.sorteios({"a": conversa(*falas, **k)}, txt)


def test_condicao_se_separa_em_sorte_e_resto():
    assert f.partes(' RandomNum(3,1)\r\nGlobal("X","GLOBAL",0) // nota\r\n') == (["randomnum(3,1)"], ('global("x","global",0)',))


def test_so_papo_repete_e_texto_igual_e_unica():
    assert um((1, "RandomNum(2,1)", fim), (2, "RandomNum(2,2)", fim))[0]["classe"] == "repete"
    assert um((1, "RandomNum(2,1)", fim), (3, "RandomNum(2,2)", fim))[0]["classe"] == "unica"


def test_registro_so_por_sorte():
    r = um((1, "RandomNum(2,1)", fim), (4, "RandomNum(2,2)", (0x10, 90, "", "", None, 0)))[0]
    assert r["classe"] == "registro" and r["falas"][1]["diario"] == [90]
    # as duas dao a MESMA linha, em numeros diferentes: a sorte nao esconde nada
    assert um((1, "RandomNum(2,1)", (0x10, 91, "", "", None, 0)), (4, "RandomNum(2,2)", (0x10, 90, "", "", None, 0)))[0]["classe"] == "repete"


def test_registro_pela_acao_e_por_outra_conversa():
    c = {"a": conversa((1, "RandomNum(2,1)", fim), (4, "RandomNum(2,2)", (0, 0, "", "", "b", 0))), "b": conversa((2, None, (0, 0, "", "AddJournalEntry(92,INFO)", None, 0)))}
    assert f.sorteios(c, txt)[0]["falas"][1]["diario"] == [92]


def test_volta_da_conversa_nao_prende():
    assert um((1, "RandomNum(2,1)", (0, 0, "", "", "a", 1)), (2, "RandomNum(2,2)", (0, 0, "", "", "a", 0)))[0]["classe"] == "repete"


def test_loja_e_servico():
    assert um((1, "RandomNum(2,1)", (0, 0, "", 'StartStore("x",LastTalkedToBy())', None, 0)), (2, "RandomNum(2,2)", fim))[0]["classe"] == "servico"


def test_condicoes_diferentes_sao_sorteios_diferentes():
    g = 'Global("X","GLOBAL",1)\n'
    assert [len(s["falas"]) for s in um((1, "RandomNum(2,1)", fim), (2, "RandomNum(2,2)", fim), (1, g + "RandomNum(2,1)", fim))] == [2, 1]


def test_frase_final_e_numero_sem_fala():
    r = um((1, "RandomNum(3,1)", fim), (2, "RandomNum(3,2)", fim), solta=True)[0]
    assert r["sobra"] == [3] and not r["final"]  # True() e condicao: nao esta no resto do sorteio
    r = f.sorteios({"a": ([(0, 1, "RandomNum(2,1)\nA()"), (0, 1, "RandomNum(2,2)\nA()"), (0, 1, "A()")], [fim], [1, 2, 4])}, txt)[0]
    assert r["final"] and r["sobra"] == []


def test_quem_so_repete_o_registro_alheio():
    c = {"a": conversa((1, None, (0x10, 90, "", "", None, 0))), "b": conversa((1, None, (0x10, 91, "", "", None, 0))),
         "c": conversa((1, None, (0x10, 90, "", "SetQuestDone(92)", None, 0))), "d": conversa((1, None, (0x10, 90, "", "", None, 0)))}
    iguais, sem = f.grupos_iguais(c, txt, {"a": 1, "b": 1, "c": 1})
    assert iguais == {"ouro na mina": ["a", "b", "c"]} and sem == {"a": ["b", "c"], "b": ["a", "c"]}  # c conta dos lobos; d nao tem quem fale


def test_fala_com_trava_propria_nao_conta():
    trava = lambda k: (0, 0, "", f'SetGlobal("V{k}","LOCALS",1)', None, 0)  # noqa: E731
    r = um((1, 'RandomNum(2,1)\nGlobal("V1","LOCALS",0)\nGlobal("V2","LOCALS",0)', trava(1)), (2, 'RandomNum(2,2)\nGlobal("V1","LOCALS",0)\nGlobal("V2","LOCALS",0)', trava(2)))[0]
    assert r["classe"] == "servico" and all(x["uma_vez"] for x in r["falas"]) and not f.conta_no_p306(r)
    r = um((1, 'RandomNum(2,1)\nGlobal("V1","LOCALS",0)', trava(1)), (2, 'RandomNum(2,2)\nGlobal("V1","LOCALS",0)', trava(9)))[0]
    assert f.conta_no_p306(r)  # a segunda nao tranca nada


def test_companheiro_e_fala_com_condicao_propria():
    sai = (0, 0, "", "LeaveParty()", None, 0)
    assert um((1, "RandomNum(2,1)", sai), (2, "RandomNum(2,2)", sai))[0]["classe"] == "companheiro"
    assert [s["classe"] for s in um((1, 'RandomNum(2,1)\nInParty("a")', fim), (2, 'RandomNum(2,2)\nInParty("b")', fim))] == ["condicao", "condicao"]


def test_sorteio_na_resposta():
    es = [(0, 2, None), (2, 1, None)]
    rs = [(2, 0, "RandomNum(2,1)", "", "a", 1), (2, 0, "RandomNum(2,2)", "", None, 0), (0x10, 90, "", "", None, 0)]
    assert f.nas_respostas({"a": (es, rs, [1, 2])}, txt) == [{"conversa": "a", "estado": 0, "ramos": 2, "escondido": ["ouro na mina"]}]


def test_quem_so_diz_o_que_os_outros_dizem():
    def s(n, *textos):
        return {"conversa": n, "falas": [{"texto": x} for x in textos]}
    r = f.sem_nada_novo([s("a", "Os lobos descem da mata.", "Ola."), s("b", "Os lobos  descem da MATA.", "Compro peles de urso aqui."), s("c", "Ola.", "Tchau.")])
    assert r == {"a": ["b"]}  # b tem as peles; c so diz frase curta


def test_numero_sem_fala_so_conta_se_ninguem_cobre():
    r = um((1, "RandomNum(3,1)", fim), (2, "RandomNum(3,2)", fim))
    assert f.mudos(r) == {"a": [(3, [], [3])]}
    g = 'A()\n'
    r = um((1, g + "RandomNum(2,1)", fim), (2, "RandomNum(2,2)", fim), (4, "RandomNum(2,1)", fim))
    assert f.mudos(r) == {}


def test_registro_que_so_a_sorte_da():
    c = {"a": conversa((1, "RandomNum(2,1)", (0x10, 92, "", "", None, 0)), (4, "RandomNum(2,2)", (0x10, 90, "", "", None, 0))), "b": conversa((1, None, (0x10, 91, "", "", None, 0)))}
    sorte, unicos = f.so_por_sorte(f.sorteios(c, txt), c, txt, {"a": 1, "b": 1})
    assert set(sorte) == {"ouro na mina", "lobos na mata"} and unicos == ["lobos na mata"]  # do ouro o b tambem fala
