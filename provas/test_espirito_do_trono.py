"""o conserto espirito_do_trono.tph, instalado num jogo minimo a parte (JOGO so e lido): python3 -m pytest test_espirito_do_trono.py"""
import os
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import provar_cenas_presas as cp  # noqa: E402
import saidas_p35 as s  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

JOGO = Path(os.environ.get("JOGO", Path.home() / "Jogos/_prova-congelada"))
FORA = {"Khalid", "Dynaheir", "Skie"}  # a historia os mata


@pytest.fixture(scope="module")
def novo():
    return cp.consertados(JOGO, ("fatesp.dlg", "ar4500.bcs"), "espirito_do_trono.tph")


def blocos(b):
    return [x for x in b.decode("latin-1").split("CR\n") if re.search(r"\n(?:\d+AC\n)?.*197OB", x, re.S) and "Summoned" in x]


def chamados(b):
    return {re.search(r'GLOBAL(\w+)Summoned', x)[1] for x in blocos(b)}


def test_todo_nome_da_lista_tem_quem_o_traga(novo):
    velho = Leitor(JOGO)
    lista = {m for _g, ts, _r in s.ler_dlg(novo["fatesp.dlg"]) for c, a, _p, n in ts if n == 9 for m in re.findall(r'"(\w+)Summoned"', a)}
    assert len(lista) == 46
    assert lista - chamados(novo["ar4500.bcs"]) == FORA
    antes = velho.ler("ar4500", "bcs")
    assert len(chamados(novo["ar4500.bcs"]) - chamados(antes)) == (22 if "Kivan" not in chamados(antes) else 0)


def test_so_a_condicao_mudou_na_lista(novo):
    a, b = (s.ler_dlg(x) for x in (Leitor(JOGO).ler("fatesp", "dlg"), novo["fatesp.dlg"]))
    assert [(r, [(x[1], x[2], x[3]) for x in ts]) for _g, ts, r in a] == [(r, [(x[1], x[2], x[3]) for x in ts]) for _g, ts, r in b]
    marca = {m for _g, ts, _r in b for c, *_ in ts for m in re.findall(r'"(\w+)PartyBG2"', c)}
    andou = {m for _g, ts, _r in b for c, *_ in ts for m in re.findall(r'BeenInParty\("(\w+)"\)', c)}
    assert len(marca) == 24 and len(andou) == 22 and not marca & andou and FORA < marca


def test_quem_ja_ouviu_o_nao_ganha_a_opcao_de_volta(novo):
    reabre = [x for x in novo["ar4500.bcs"].decode("latin-1").split("CR\n") if re.search(r'16399 2 0 0 0 "GLOBAL\w+Summoned"', x)]
    assert len(reabre) == 22


def test_o_que_a_area_ja_fazia_continua(novo):
    antes = Leitor(JOGO).ler("ar4500", "bcs").decode("latin-1").split("CR\n")
    depois = novo["ar4500.bcs"].decode("latin-1").split("CR\n")
    assert [x for x in antes if x.strip() not in {y.strip() for y in depois}] == []
