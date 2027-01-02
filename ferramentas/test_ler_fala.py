"""ler_fala mostra quem leva a uma fala, acha a anotacao adiante e le a lista do respostas_gemeas"""
import ler_fala as f


def r(acao="", diario=None, para=None, dlg="a", texto=None):
    return {"texto": texto, "cond": "", "acao": acao, "diario": diario, "fim": para is None, "dlg": dlg, "fala": para or 0}


A = [(1, "", [r(para=1), r(para=2, texto=7)]), (2, "", [r(para=3)]), (3, "", [r()]), (4, "", [r(acao="AddJournalEntry(500,QUEST)")])]
TXT = {1: "ola", 2: "sim", 3: "nao", 4: "fim", 7: "recuso", 500: "a pagina"}.get


def test_quem_leva():
    assert f.quem_leva("a", A, 2) == [(0, 1)] and f.quem_leva("b", A, 2) == []


def test_adiante_acha_a_anotacao_so_no_caminho_que_a_tem():
    abre = lambda n: A if n == "a" else []  # noqa: E731
    assert f.adiante(abre, "a", 1, {500}) == ("a", 3)
    assert f.adiante(abre, "a", 2, {500}) is None and f.adiante(abre, "a", 1, {501}) is None
    assert f.adiante(abre, "a", 1, {500}, passos=0) is None


def test_conversa_em_circulo_acaba():
    assert f.adiante(lambda n: [(1, "", [r(para=0)])], "a", 0, {500}) is None


def test_sobra_traz_pagina_irma_e_quem_leva():
    sai = []
    f.sobra(["a:2.0\tfalta diario 500\t(sem resposta)", "4607 conversas; 1 resposta a ler"], lambda n: A, TXT, sai.append)
    tudo = "\n".join(sai)
    assert "PAGINA 500: a pagina" in tudo and 'IRMA "fim" 3.0' in tudo and '<- "ola" 0.1' in tudo and "ADIANTE" not in tudo
