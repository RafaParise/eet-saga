"""gerar_registro_primeiro.py: plano, gatilho e conferencia, com conversa de mentira e sem o jogo"""
import copy

import gerar_registro_primeiro as g


def conversa():
    """0 missao; 1 e 2 so papo; 3 e 4 dao registro (sorteio de 1 a 4)"""
    gat = ['Global("Q","GLOBAL",1)', "RandomNum(4,1)", "RandomNum(4,2)", "RandomNum(4,3)", "RandomNum(4,4)"]
    r = {"bandeira": 8, "texto": None, "diario": None, "quando": None, "faz": "", "vai": None}
    return {"estados": [(100 + i, i, 1, i) for i in range(5)], "gatilhos": gat, "respostas": [dict(r) for _ in range(5)]}


S = [{"classe": "registro", "conversa": "a", "criaturas": ["x"], "falas": [{"estado": 1, "diario": []}, {"estado": 2, "diario": []}, {"estado": 3, "diario": [7]}, {"estado": 4, "diario": [8]}]}]
txt = {7: "Ouro.", 8: "Lobos."}.get


def montada():
    v = conversa()
    p = g.planejar(S, {"a": v}, txt)["a"]
    n = copy.deepcopy(v)
    n["gatilhos"] = [g.gatilho_novo(v["gatilhos"][i], p["marca"][i], [(x, v["gatilhos"][e]) for e, x in p["marca"].items()]) if i in p["marca"] else v["gatilhos"][i] for i in p["ordem"]]
    n["estados"] = [(*e[:3], p["ordem"].index(i)) for i, e in enumerate(v["estados"])]
    for e, var in p["marca"].items():
        n["respostas"][e]["faz"] = f'SetGlobal("{var}","GLOBAL",1)'
    return v, n, p


def test_plano_poe_o_registro_na_frente_do_sorteio_e_atras_da_missao():
    assert montada()[2]["ordem"] == [0, 3, 4, 1, 2]


def test_certo():
    v, n, p = montada()
    assert g.conferir(v, n, p) == []


def test_depois_de_ditas_o_sorteio_e_o_de_antes():
    v, n, p = montada()
    assert [g.abre(n, k, set(), set(p["marca"].values())) for k in (1, 2, 3, 4)] == [g.abre(v, k, set(), set()) for k in (1, 2, 3, 4)] == [1, 2, 3, 4]


def test_defeitos_aparecem():
    v, n, p = montada()
    x = copy.deepcopy(n); x["respostas"][3]["faz"] = ""  # noqa: E702
    assert g.conferir(v, x, p) [:1] == ["acao da resposta 3"]
    x = copy.deepcopy(n); x["estados"][1] = (999, *x["estados"][1][1:])  # noqa: E702
    assert "mudou fala ou resposta de algum estado" in g.conferir(v, x, p)
    assert any("registros" in r for r in g.conferir(v, v, p))  # a conversa de hoje reprova


def test_mesma_linha_do_diario_mesma_variavel():
    assert g.variavel({"ouro.", "lobos."}) == g.variavel({"lobos.", "ouro."}) != g.variavel({"ouro."})


def test_fala_dita_nao_passa_na_frente_de_uma_nova():
    v, n, p = montada()
    assert [g.abre(n, 3, set(), d) for d in (set(), {p["marca"][3]}, set(p["marca"].values()))] == [3, 4, 3]


def test_outra_que_nao_pode_sair_nao_cala_ninguem():
    a, b = 'RandomNum(2,1)', 'GlobalLT("Chapter","GLOBAL",8)\nRandomNum(2,2)'
    t = g.gatilho_novo(a, "UVR00000001", [("UVR00000001", a), ("UVR00000002", b)])
    dita = {"UVR00000001"}
    assert g.vale(t, 1, set(), dita)  # fora do capitulo a outra nao sai: esta pode repetir
    assert not g.vale(t, 1, {'globallt("chapter","global",8)'}, dita)  # no capitulo, espera a outra
    assert g.vale(t, 1, {'globallt("chapter","global",8)'}, dita | {"UVR00000002"})


def test_mesmo_registro_por_duas_falas_conta_as_duas_condicoes():
    t = g.gatilho_novo("RandomNum(3,1)", "UVR00000001", [("UVR00000002", 'A()\nRandomNum(3,2)'), ("UVR00000002", 'B()\nRandomNum(3,3)')])
    dita = {"UVR00000001"}
    assert g.vale(t, 1, set(), dita) and not g.vale(t, 1, {"a()"}, dita) and not g.vale(t, 1, {"b()"}, dita)
