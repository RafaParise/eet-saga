"""testes do gerar_fala_uma_vez.py e do frases_finais.py, sem o jogo (parise-linux, 30/12/2026)"""
import re

import pytest

import frases_finais as ff
import gerar_fala_uma_vez as q


def conversa(aberturas, escolhas=None):
    """(lida, conversas) de mentira: aberturas = [(gatilho ou None, texto)]; escolhas = {estado: [(bandeira, registro, acao, vai)]}, sem elas a fala so acaba"""
    escolhas = escolhas or {}
    estados, est2, gat, resp, resp2, textos = [], [], [], [], [], []
    for i, (g, texto) in enumerate(aberturas):
        saidas = escolhas.get(i, [(0, 0, "", None)])
        estados.append((i, len(resp), len(saidas), len(gat) if g is not None else -1))
        est2.append((len(resp), len(saidas), g))
        textos.append(texto)
        if g is not None:
            gat.append(g)
        for b, j, acao, vai in saidas:
            resp.append({"bandeira": b, "texto": 1 if b & 1 else None, "diario": j or None, "quando": None, "faz": acao, "vai": ("x", vai) if vai is not None else None})
            resp2.append((b, j, "", acao, "x" if vai is not None else None, vai or 0))
    return {"estados": estados, "gatilhos": gat, "respostas": resp}, {"x": (est2, resp2, textos)}


def instalar(lida, p):
    """o que o WeiDU faria com o plano"""
    est, gat = [], []
    resp = [dict(r) for r in lida["respostas"]]
    liga = lambda r, v: resp[r].update(faz=resp[r]["faz"] + f' SetGlobal("{v}","GLOBAL",1)')
    for i, x in p["falas"].items():
        a, n = lida["estados"][i][1:3]
        for r in range(a, a + n) if x["jeito"] != "fica" else ():
            liga(r, x["var"])
        for b, k in x.get("onde", ()):
            liga(lida["estados"][b][1] + k, x["aceita"])
    onde, novos = {}, []
    for i in p["ordem"]:
        if isinstance(i, int):
            onde[i] = len(gat)
            gat.append("\n".join(q.escreve_clausulas(q.gatilho(p["falas"][i]))) if i in p["falas"] else lida["gatilhos"][lida["estados"][i][3]])
        else:
            for k, _ in enumerate(p["frases"]):
                novos.append((1, 0, 0, len(gat)))
                gat.append("\n".join(q.escreve_clausulas([*p["finais"][i[1]], *([(f"RandomNum({len(p['frases'])},{k + 1})",)] if k + 1 < len(p["frases"]) else [])])))
    est = [(*e[:3], onde.get(i, -1)) for i, e in enumerate(lida["estados"])] + novos
    return {"estados": est, "gatilhos": gat, "respostas": resp}


def tudo(aberturas, escolhas=None, tipo="povo", gente=1, alheios=(), registros=None):
    import falas_sorteadas as f
    lida, conv = conversa(aberturas, escolhas)
    txt = lambda j: (registros or {}).get(j) or (aberturas[j][1] if j < len(aberturas) else f"registro {j}")
    conv = {"x": (*conv["x"][:2], list(range(len(aberturas))))}
    p = q.planejar("x", lida, f.sorteios(conv, txt), q.Caminhos(conv), txt, set(alheios), tipo, gente)
    return p, lida, instalar(lida, p), {i: f.igual(a[1]) for i, a in enumerate(aberturas)}


def certo(*a, **k):
    p, lida, nova, textos = tudo(*a, **k)
    ruim, novas = q.conferir(lida, nova, p, textos)
    assert not ruim
    return p, novas


TRES = [(f"RandomNum(3,{k})", f"fala numero {k}") for k in (1, 2, 3)]


def test_tres_falas_e_a_final():
    p, novas = certo(TRES)
    assert [x["jeito"] for x in p["falas"].values()] == ["vez"] * 3
    assert p["ordem"] == [0, 1, 2, ("fim", 0)] and not novas


def test_a_que_da_registro_sai_na_frente():
    p, _ = certo(TRES, {2: [(0, 90, "", None)]})
    assert p["ordem"][0] == 2


def test_loja_nunca_fecha_e_dispensa_a_final():
    p, _ = certo(TRES, {1: [(0, 0, 'StartStore("x",Player1)', None)]})
    assert p["falas"][1]["jeito"] == "centro" and not p["finais"] and p["ordem"] == [0, 2, 1]


def test_loja_que_divide_a_vez_com_abertura_sem_sorteio():
    """o caso do bently: sem o sorteio de antes, a saudacao dele nunca mais sairia"""
    p, _ = certo([("RandomNum(2,1)", "compre aqui"), ("True()", "bem-vindo")], {0: [(0, 0, 'StartStore("x",Player1)', None)]})
    assert p["falas"][0]["volta"] == [("RandomNum(2,1)",)]


def test_missao_recusavel_no_meio_volta_ate_aceitar():
    recusavel = {1: [(1, 0, 'SetGlobal("MISSAO","GLOBAL",1)', None), (1, 0, "", None)]}
    p, _ = certo(TRES, recusavel)
    assert p["falas"][1]["jeito"] == "oferta" and p["falas"][1]["onde"] == [(1, 0)] and p["finais"]


def test_escolha_do_motor_nao_e_recusa():
    p, _ = certo(TRES, {1: [(0, 0, 'SetGlobal("MISSAO","GLOBAL",1)', None), (0, 0, "", None)]})
    assert p["falas"][1]["jeito"] == "vez"


def test_grupo_inteiro_de_missao_vira_centro():
    r = [(1, 0, 'SetGlobal("MISSAO","GLOBAL",1)', None), (1, 0, "", None)]
    p, _ = certo(TRES, {0: r, 1: r, 2: r})
    assert {x["jeito"] for x in p["falas"].values()} == {"centro"} and not p["finais"]


def test_primeira_conversa_com_missao_fica_como_esta():
    a = [(f"NumTimesTalkedTo(0)\nRandomNum(2,{k})", f"ola {k}") for k in (1, 2)]
    p, *_ = tudo(a, {0: [(0, 0, 'SetGlobal("M","GLOBAL",1)', None)]})
    assert not p["falas"] and len(p["fora"]) == 2


def test_sorteio_com_buraco_ganha_final_no_fim_e_ninguem_fica_calado():
    p, _ = certo([("RandomNum(4,1)", "a b c d"), ("RandomNum(4,2)", "e f g h"), ('Global("Q","GLOBAL",1)', "missao")])
    assert p["ordem"] == [0, 1, 2, ("fim", 0)]


def test_grupo_completo_continua_escondendo_o_que_escondia():
    p, novas = certo([('Global("H","GLOBAL",1)\nRandomNum(2,1)', "saia daqui ja"), ('Global("H","GLOBAL",1)\nRandomNum(2,2)', "some da minha frente"), ("True()", "ola, amizade")])
    assert p["ordem"] == [0, 1, ("fim", 0), 2] and not novas


def test_or_so_de_sorteio_e_trocado_e_or_misturado_fica_de_fora():
    p, _ = certo([("OR(2)\nRandomNum(3,1)\nRandomNum(3,2)", "um dois tres quatro"), ("RandomNum(3,3)", "cinco seis sete oito")])
    assert p["ordem"][-1] == ("fim", 0) and p["falas"][0]["numeros"] == {1, 2}
    with pytest.raises(ValueError):
        q.separar('OR(2)\nRandomNum(3,1)\nGlobal("A","GLOBAL",1)')


def test_vizinho_com_a_mesma_fala_divide_a_variavel_e_registro_alheio_tambem():
    a, *_ = tudo(TRES)
    b, *_ = tudo([("RandomNum(1,1)", "Fala  NUMERO 2")])
    assert a["falas"][1]["var"] == b["falas"][0]["var"]
    c, *_ = tudo(TRES, {0: [(0, 90, "", None)]}, alheios={"registro 90"})
    d, *_ = tudo([("RandomNum(2,1)", "outra coisa"), ("RandomNum(2,2)", "mais outra")], {1: [(0, 90, "", None)]}, alheios={"registro 90"})
    assert c["falas"][0]["var"] == d["falas"][1]["var"]


def test_objeto_nao_ganha_frase():
    p, _ = certo(TRES, tipo="objeto")
    assert not p["finais"] and [x["jeito"] for x in p["falas"].values()] == ["vez", "vez", "fica"]


def test_muita_gente_ganha_tres_finais_e_a_ultima_nao_sorteia():
    p, _ = certo(TRES, gente=9)
    d, tra = q.escrever({"x": p})
    assert len(p["frases"]) == 3 and d.count("RandomNum(3,") == 2 and tra.count("@") == 3


def test_sem_condicao_o_gatilho_e_true_e_nunca_vazio():
    p, *_ = tudo(TRES)
    d, _ = q.escrever({"x": p})
    assert re.search(r"IF WEIGHT #\d+ ~\s+True\(\)", d) and not re.search(r"~\s+~ THEN", d)


@pytest.mark.parametrize("estraga, diz", [
    (lambda n, p: n["gatilhos"].__setitem__(1, "RandomNum(3,2)"), "repete"),
    (lambda n, p: n["gatilhos"].__setitem__(3, "False()"), "calada"),
    (lambda n, p: n["gatilhos"].__setitem__(2, "False()"), "nunca mais sai"),
    (lambda n, p: n["respostas"][0].update(faz=""), "nao liga"),
    (lambda n, p: n["respostas"][1].update(diario=5), "mudou"),
    (lambda n, p: n["respostas"][1].update(faz=n["respostas"][1]["faz"] + " Enemy()"), "acao"),
])
def test_a_conferencia_pega_o_estrago(estraga, diz):
    p, lida, nova, textos = tudo(TRES)
    estraga(nova, p)
    assert any(diz in x for x in q.conferir(lida, nova, p, textos)[0])


def test_as_frases_servem_a_quem_nunca_falou_e_nao_dizem_o_sexo():
    todas = [x for v in ff.FRASES.values() for x in v]
    assert len(set(todas)) == len(todas) and all(3 <= len(v) for v in ff.FRASES.values())
    for x in todas:
        assert not re.search(r"\b(já (contei|falei|disse)|obrigad[oa]|cansad[oa]|ocupad[oa]|vocês|amig[oa]|senhor|senhora)\b", x, re.I), x
        assert len(x) < 70 and "~" not in x and "@" not in x


@pytest.mark.parametrize("corpo, tipo", [("BOY", "crianca"), ("STATIC_BOY", "crianca"), ("NOBLE_MAN", "nobre"), ("FAT_WOMAN", "povo"), ("FIGHTER_MALE_DWARF", "guarda"), ("CLERIC_MALE_HUMAN_LOW", "clero"), ("STATIC_HUMANCLERIC_MAN_CHAIR", "taverna"),
                                         ("KEG2", "objeto"), ("DRIDER_FEMALE", "monstro"), ("SLEEPING_MAN_HUMAN", "deitado"), ("SLAVE", "mendigo"), ("", "povo")])
def test_tipo_do_corpo(corpo, tipo):
    assert ff.tipo_do_corpo(corpo) == tipo


def test_corpos_diferentes_viram_povo():
    assert ff.tipo_da_conversa({"BOY", "NOBLE_MAN"}) == "povo" and ff.tipo_da_conversa({"BOY", "GIRL"}) == "crianca"


def test_o_que_sobra_depois_de_instalado():
    import falas_sorteadas as f
    p, _lida, nova, textos = tudo(TRES)
    finais = p["frases"]
    texto = lambda i: textos.get(i) or finais[0]
    estados = [(e[1], e[2], nova["gatilhos"][e[3]]) for e in nova["estados"][:3]] + [(0, 0, "RandomNum(3,1)")]
    conv = {"x": (estados, [(0, 0, "", "", None, 0)] * 3, [0, 1, 2, 3])}
    gat = {"x": {i: e[2] for i, e in enumerate(estados)}}
    assert q.ja_instalado(conv) == 3 and q.sobra(f.sorteios(conv, texto), gat, bool) == []
    velha = {"x": ([(i, 1, g) for i, (g, _) in enumerate(TRES)], [(0, 0, "", "", None, 0)] * 3, [0, 1, 2])}
    assert not q.ja_instalado(velha) and len(q.sobra(f.sorteios(velha, texto), {"x": {i: g for i, (g, _) in enumerate(TRES)}}, bool)) == 3
    assert q.sobra(f.sorteios(velha, texto), {"x": {}}, lambda n: False) == []


# ---- por cima do componente dos registros primeiro (2520)

def com_2520(aberturas, marcas):
    """as aberturas como o gerar_registro_primeiro.py as deixa; marcas = {estado: variavel}"""
    import gerar_registro_primeiro as g
    falas = [(v, aberturas[i][0]) for i, v in sorted(marcas.items())]
    return [(g.gatilho_novo(t, marcas[i], falas) if i in marcas else t, texto) for i, (t, texto) in enumerate(aberturas)]


DOIS_REGISTROS = [('RandomNum(4,1)\nGlobal("Chapter","GLOBAL",2)', "um"), ('RandomNum(4,2)\nGlobal("Chapter","GLOBAL",2)', "dois"), ('RandomNum(4,3)\nGlobal("Chapter","GLOBAL",2)\n!Dead("bento")', "tres"),
                  ('RandomNum(4,4)\nGlobal("Chapter","GLOBAL",2)', "quatro")]
MARCAS = {1: "UVR0000000A", 2: "UVR0000000B"}


def test_o_gatilho_do_2520_volta_a_ser_o_de_antes():
    depois = com_2520(DOIS_REGISTROS, MARCAS)
    assert "UVR0000000A" in depois[1][0] and "UVR0000000B" in depois[1][0]
    limpo = lambda t: [tuple(map(q.chave, c)) for c in q.clausulas(t)]
    for (antes, _), (agora, _) in zip(DOIS_REGISTROS, depois):
        assert limpo(q.sem_registro(agora)) == limpo(antes)


def test_gatilho_sem_uvr_nao_e_tocado():
    t = '  OR(2)\n Global("A","GLOBAL",1) // nota\n  RandomNum(2,1)'
    assert q.sem_registro(t) is t and q.sem_registro(None) is None


def test_acao_do_2520_nao_conta_como_servico_e_a_outra_fica():
    import gerar_registro_primeiro  # noqa: F401
    lida, conv = conversa(DOIS_REGISTROS, {1: [(0, 7, 'SetGlobal("MINHA","GLOBAL",1)\nSetGlobal("UVR0000000A","GLOBAL",1)', None)]})
    faz = q.lida_sem_registro(lida)["respostas"][1]["faz"]
    assert faz == 'SetGlobal("MINHA","GLOBAL",1)'
    assert q.conversas_sem_registro(conv)["x"][1][1][3] == faz


def test_o_plano_por_cima_do_2520_e_o_mesmo_de_sem_ele():
    import falas_sorteadas as f
    registros = {900: "registro a", 901: "registro b"}
    escolhas = {1: [(0, 900, "", None)], 2: [(0, 901, "", None)]}
    escolhas_2520 = {i: [(0, e[0][1], f'SetGlobal("{MARCAS[i]}","GLOBAL",1)', None)] for i, e in escolhas.items()}
    limpo, _ = certo(DOIS_REGISTROS, escolhas, registros=registros)
    depois = com_2520(DOIS_REGISTROS, MARCAS)
    lida, conv = conversa(depois, escolhas_2520)
    txt = lambda j: registros.get(j) or depois[j][1]
    conv = q.conversas_sem_registro({"x": (*conv["x"][:2], list(range(4)))})
    velha = q.lida_sem_registro(lida)
    p = q.planejar("x", velha, f.sorteios(conv, txt), q.Caminhos(conv), txt, set(), "povo", 1)
    assert not p["fora"] and p["ordem"] == limpo["ordem"]
    assert {i: (x["var"], x["jeito"]) for i, x in p["falas"].items()} == {i: (x["var"], x["jeito"]) for i, x in limpo["falas"].items()}
    # instalado sobre a conversa COM as marcas: as acoes do 2520 ficam, os gatilhos dele saem
    nova = instalar(lida, p)
    assert not any("UVR" in t for t in nova["gatilhos"]) and any("UVR" in r["faz"] for r in nova["respostas"])
    assert not q.conferir(velha, q.lida_sem_registro(nova), p, {i: f.igual(a[1]) for i, a in enumerate(depois)})[0]


def troca_marca(nova, de, para):
    nova["gatilhos"] = [g.replace(de, para) for g in nova["gatilhos"]]
    for r in nova["respostas"]:
        r["faz"] = r["faz"].replace(de, para)


def test_texto_corrigido_depois_de_instalado_nao_e_defeito():
    """zero de 01/01/2027: "Selune" virou "Selûne" depois do 2530, e a 60ytarch, certa, saiu com 10 defeitos"""
    p, lida, nova, textos = tudo(TRES)
    troca_marca(nova, p["falas"][1]["var"], "UVF00000001")
    assert q.conferir(lida, nova, p, textos)[0]
    assert q.conferir(lida, q.mesma_marca(nova, p, lida["estados"]), p, textos)[0] == []


@pytest.mark.parametrize("estraga", [
    lambda n, p: troca_marca(n, p["falas"][1]["var"], p["falas"][0]["var"]),  # duas falas com a mesma marca: uma cala a outra
    lambda n, p: n["respostas"][1].update(faz=n["respostas"][1]["faz"].replace(p["falas"][1]["var"], "UVF00000001")),  # liga uma, o gatilho espera outra
    lambda n, p: n["respostas"][1].update(faz=""),
])
def test_marca_trocada_de_verdade_continua_acusada(estraga):
    p, lida, nova, textos = tudo(TRES)
    estraga(nova, p)
    assert q.conferir(lida, q.mesma_marca(nova, p, lida["estados"]), p, textos)[0]
