"""pacotes_de_resistencia.py: o que e pacote, o que e repetido, quem tem motivo para ficar, e o texto contra o numero."""
import json
from pathlib import Path

import pytest

import pacotes_de_resistencia as m

JOGO = next((p for n in ("_prova-final", "_prova-leva18f", "_prova-congelada") if (p := Path.home() / "Jogos" / n).joinpath("chitin.key").exists()), Path("/nao-ha"))  # a 1a saiu do disco e os seis pulavam calados
com_jogo = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="sem a copia do jogo")


def ef(op, p1=0, p2=0, rec="", **k):
    return {"op": op, "alvo": 1, "p1": p1, "p2": p2, "tempo": 9, "resist": 0, "dur": 0, "prob": (0, 100), "rec": rec, "dados": (0, 0), "save": 0, "bonus": 0, "esp": 0, **k}


def pac(cod, *efs, barra=False, quem=(("ficha", "x"),), origem="univo_eet"):
    return {"codigo": cod, "ext": "spl", "barra_a_si": barra, "formas": [(1, list(efs))], "quem": list(quem), "origem": origem}


@pytest.fixture(scope="module")
def g():
    return m.Pacotes(JOGO)


def test_numero_que_barra_a_si_fica_e_imunidade_junta():
    mot = {"familias": [{"padrao": "^uv[a-z]{2}\\d", "barra_a_si": True, "so_numero": True, "motivo": "multiclasse"}]}
    soma, imune = ef(28, 50), ef(292, 0, 1)
    assert m.dividido([pac("uvaa01", soma, barra=True), pac("uvbb01", soma, barra=True), pac("spcl900", soma)], mot) == (["multiclasse"], [])
    assert len(m.dividido([pac("uvaa01", imune, barra=True), pac("uvbb01", imune, barra=True)], mot)[1][0]) == 2
    assert len(m.dividido([pac("spcl900", soma), pac("spcl901", soma), pac("uvaa01", soma, barra=True)], mot)[1][0]) == 2


def test_traco_de_raca_nao_cobra_o_feitico_igual_nem_a_copia_comprada_sem_uso():
    """01/01/2027: com o 2870 posto, 18 grupos diziam "falta juntar": o traco da raca e um feitico que se lanca, e 3 itens do .bif que ninguem mais usa"""
    mot, f = {"familias": [{"padrao": r"^uvtrc\d{3}$", "motivo": "raca"}], "grupos": {"spin1,spin2,spin3": "nome"}}, ef(44, 1)
    assert m.dividido([pac("spin1", f), pac("uvtrc009", f)], mot) == (["raca"], [])
    assert m.dividido([pac("spin1", f), pac("spin2", f), pac("uvtrc009", f)], mot) == (["nome", "raca"], [])
    assert m.dividido([pac("spin1", f), pac("outro", f), pac("uvtrc009", f)], mot)[1], "sem motivo escrito continua cobrado"
    assert m.dividido([pac("anel1", f), pac("anel2", f, quem=(), origem="jogo comprado, mudado por x")], {})[1] == []
    assert m.dividido([pac("anel1", f), pac("anel2", f, quem=())], {})[1], "copia nossa sem uso sai"


def test_texto_diz_numero():
    assert m.alegacoes("- Resistência ao Fogo: +40%") == [("- Resistência ao Fogo: +40%", {30}, 40)]
    assert m.alegacoes("50% Resistência à Magia")[0][1:] == ({166}, 50)
    assert m.alegacoes("+1 nas Jogadas de Salvamento contra magias")[0][1:] == ({37, 325}, 1)
    assert m.alegacoes("Fogo das Fadas 3/dia") == []


@com_jogo
def test_mesmo_efeito_escrito_de_dois_jeitos(g):
    frio = ef(28, 50)
    assert g.chave([(1, [frio])]) == g.chave([(1, [{**frio, "tempo": 1}])])
    assert g.chave([(1, [frio])]) != g.chave([(1, [{**frio, "p1": 25}])])
    assert g.chave([(1, [frio, frio])]) != g.chave([(1, [frio])]), "numero soma: duas vezes e outro valor"
    assert g.chave([(1, [ef(101, 0, 24)] * 2)]) == g.chave([(1, [ef(101, 0, 24)])]), "imunidade nao soma"
    assert g.chave([(1, [{**frio, "alvo": 3}])]) != g.chave([(1, [frio])]), "o grupo todo nao e a propria pessoa"


@com_jogo
def test_o_que_e_pacote(g):
    assert g.feitico("sr_drow")[0] and g.feitico("spcl105")[0]
    assert g.feitico("spwi319")[0] is None and "acaba" in g.feitico("spwi319")[1]  # Protecao contra o Fogo dura rodadas
    assert g.peca("ring95")[0] and g.peca("ghoul1")[0] is None
    assert "magia" in m.finalidades(g, [ef(166, 50)]) and m.finalidades(g, [ef(101, 0, 109)]) == ["imunidade a ficar preso"]


@com_jogo
def test_sub_raca_acha_o_pacote_pelo_roteiro(g):
    s = {n: (t, p) for n, t, p in m.subracas(g)}
    t, p = s["drow"]
    assert p == ["sr_drow"]
    efs = [e for x in g.spl("sr_drow")[1]["niveis"] for e in x[2]] + g.spl("sr_drow")[1]["globais"]
    assert m.confere_texto(g, t, efs) == []
    assert m.confere_texto(g, t.replace("50% Resistência à Magia", "60% Resistência à Magia"), efs), "numero trocado no texto tem de aparecer"


@com_jogo
def test_estouro_so_lista_o_que_ainda_esta_errado(g):
    dados = json.loads(m.MOTIVOS.read_text(encoding="utf-8"))["estouro"]
    assert m.tabela_do_estouro(g, dados) and not m.tabela_do_estouro(g, [{**x, "esta": 77} for x in dados])


@com_jogo
def test_o_que_o_pacote_faz_alem_do_traco_separa_o_grupo(g):
    """31/12, 17h: raca trocada, lentidao, paralisia e ressurreicao nao sao traco, e por isso sumiam da comparacao: o orc saia como copia do goblin"""
    resto = lambda n, t="spl": g.resto((g.spl(n)[1]["globais"] + [x for *_, y in g.spl(n)[1]["niveis"] for x in y]) if t == "spl" else g.item(n)["veste"], n)  # noqa: E731
    assert len({resto(n) for n in ("uvrgob", "uvrhob", "uvrkob", "uvrorc", "uvse03a")}) == 5
    assert resto("ghost", "itm") != resto("bdnuber1", "itm") and resto("ghost", "itm") == resto("ghost2", "itm")
    assert resto("bazpatrg", "itm") != resto("fsspir", "itm")
    assert resto("minhp1", "itm") != resto("ohhexam4", "itm")
    assert resto("spin590") == resto("spdd04") == (), "traco puro nao tem resto"
    assert g.resto([ef(77), ef(172, rec="uvpm04"), ef(139)], "x") == (), "cura, tirar o menu e mensagem nao separam: a cura vai na coluna Cuidado"


@com_jogo
def test_segunda_leitura_acha_o_que_nao_e_copia():
    import conferir_pacotes as c
    junta = lambda t, *ns: [{"ext": t, "grupo": "x", "codigo": n} for n in ns]  # noqa: E731
    assert c.conferir(JOGO, junta("spl", "uvrgob", "uvrorc"))[1] and c.conferir(JOGO, junta("itm", "ghost", "bdnuber1"))[1]
    assert not c.conferir(JOGO, junta("spl", "spin590", "spdd04"))[1] and not c.conferir(JOGO, junta("itm", "ghost", "ghost2"))[1]
