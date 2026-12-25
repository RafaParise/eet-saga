"""cor_do_texto.py (P121 da EET): conta de cor, tinta, olho de gente e saída, sem abrir o jogo."""
import json
from pathlib import Path

import cor_do_texto as c
import pytest

FAIXAS = [[(200, 30, 30)] * 12, [(30, 60, 200)] * 12, [(230, 200, 60)] * 5 + [(107, 66, 21)] * 3 + [(10, 8, 5)] * 4]


@pytest.mark.parametrize("rgb, cor, sim", [
    ((200, 30, 30), "vermelho", True), ((30, 60, 200), "azul", True), ((40, 160, 50), "verde", True), ((225, 190, 60), "dourado", True), ((120, 30, 170), "roxo", True),
    ((245, 245, 245), "branco", True), ((20, 20, 20), "preto", True), ((230, 215, 175), "osso", True), ((180, 220, 250), "gelo", True), ((140, 140, 145), "prata", True),
    ((200, 30, 30), "azul", False), ((245, 245, 245), "preto", False), ((140, 140, 145), "branco", False), ((30, 60, 200), "verde", False)])
def test_cor_de_um_ponto(rgb, cor, sim):
    assert (cor in c.classes(*rgb)) == sim


def test_peso_manda_no_piso():
    frac = c.fracoes([(200, 30, 30)] * 5 + [(20, 20, 20)] * 95)
    assert c.mostra(frac, "vermelho", "detalhe") and not c.mostra(frac, "vermelho", "parte")
    assert c.mostra(frac, "azul|preto", "todo") and c.fracoes([]) == {}


def test_ponta_escura_da_faixa_nao_vira_preto():
    assert not c.tinta_mostra(FAIXAS, [2], "preto") and c.tinta_mostra(FAIXAS, [2], "bronze") and not c.tinta_mostra(FAIXAS, [250], "preto")


@pytest.mark.parametrize("tipo, espera", [("machado", [7]), ("escudo", [8]), ("elmo", [9]), ("armadura", [5]), ("capa", [5])])
def test_so_a_tinta_do_proprio_objeto(tipo, espera):
    assert c.tintas_do_objeto({"tipo": tipo, "tinta propria": {"4": 5, "20": 7, "36": 8, "52": 9}}) == espera


def test_detalhe_nao_se_cobra_do_boneco_e_sem_tinta_e_outra_coisa():
    azul = c.fracoes([(30, 60, 200)])
    assert c.julga([["joia", "vermelho", "detalhe"]], azul, [1], FAIXAS) == [("icone", "joia", "vermelho", "detalhe")]
    assert c.julga([["capa", "azul", "todo"]], azul, [], FAIXAS) == [("boneco sem tinta", "capa", "azul", "todo")]
    assert c.julga([["capa", "azul", "todo"]], azul, [0], FAIXAS) == [("boneco", "capa", "azul", "todo")]
    assert c.julga([["capa", "azul", "todo"]], azul, [1], FAIXAS) == []


def test_olho_de_gente_vale_nos_dois_sentidos_mas_nao_perdoa_o_boneco():
    azul, fato = c.fracoes([(30, 60, 200)]), [["capa", "azul", "todo"]]
    assert c.julga(fato, azul, [1], FAIXAS, "diverge") == [("icone", "capa", "azul", "todo")]
    assert c.julga([["capa", "verde", "todo"]], azul, [1], FAIXAS, "ok") == [("boneco", "capa", "verde", "todo")]


def test_peca_que_nao_aparece_no_corpo_so_responde_pelo_icone():
    verde = [["capa", "verde", "todo"]]
    assert c.julga(verde, {"verde": 0.9}, [], FAIXAS, aparece=False) == []
    assert c.julga(verde, {"verde": 0.9}, [], FAIXAS) == [("boneco sem tinta", "capa", "verde", "todo")]
    assert c.julga(verde, {"azul": 0.9}, [1], FAIXAS, aparece=False) == [("icone", "capa", "verde", "todo"), ("boneco", "capa", "verde", "todo")]


def test_fatos_bem_escritos():
    d = json.loads((Path(c.__file__).parent / "aparencia-no-texto.json").read_text(encoding="utf-8"))
    conhecidas = {"preto", "branco", "cinza", "prata", "osso", "gelo", "azul", "vermelho", "bronze", "marrom", "dourado", "verde", "roxo"}
    itens = [i for g in d["fatos"] for i in g.split(",")]
    assert len(itens) == len(set(itens)) and set(d["visto"]) <= set(itens)
    assert all(w in c.PISO and set(cor.split("|")) <= conhecidas for f in d["fatos"].values() for _, cor, w in f)
    assert all(len(a) == 8 and v in ("ok", "diverge") and (v == "ok" or nota) for a, v, nota in d["visto"].values())
