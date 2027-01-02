"""a regua da prova em partida: a ficha que o gerar_racas.py escreve passa, e a mesma sem o preco do tamanho (2540, P341) reprova"""
import struct

import pytest

import gerar_racas as r
import provar_racas_novas as p


def ficha(nome, noite=False, tamanho=True):
    """o resumo do save de quem tem exatamente os efeitos da raca"""
    x = r.dados()[nome]
    ef = [struct.unpack_from("<HBBii", e) for e in r.da_raca(nome, x)]
    ef = [(op, a, b) for op, _, _, a, b in ef if op not in (18, 171, 72) and (tamanho or (op, a) not in ((278, -1), (0, -1)))]
    if nome in r.SOL and not noite:
        ef.append((278, -1, 0))
    return {"raca": r.RACAS[nome][1], "vida": (0, p.VIDA + x["vida_nivel_1"]), "efeitos": ef + ([(208, 1, 0)] if nome == "orc" else []), "prontas": r.natos(nome), "itens": []}


SEM_BOTAO = ["orc", "goblin", "hobgoblin", "kobold", "gnoll", "bugbear", "meio-ogro", "ogro"]


@pytest.mark.parametrize("nome", SEM_BOTAO)
def test_a_ficha_certa_passa(nome):
    assert p.conferir(nome, 1, ficha(nome), ficha(nome, noite=True)) == []


@pytest.mark.parametrize("nome", [n for n in SEM_BOTAO if r.grande(r.dados()[n])] + ["minotauro"])
def test_grande_sem_o_preco_do_tamanho_reprova(nome):
    erros = p.conferir(nome, 1, ficha(nome, tamanho=False), ficha(nome, True, False))
    assert {e.split(":")[0] for e in erros} >= {"CA natural", "sol de dia", "sol de noite"}


def humano(prontas, efeitos=()):
    return {"raca": 1, "vida": (0, p.VIDA), "efeitos": list(efeitos), "prontas": prontas, "itens": []}


def test_o_poder_da_classe_no_nivel_certo_nao_e_da_raca():
    bom = humano(["UVFI01"] * 3)
    assert p.conferir("humano", 1, bom, bom) == []


def test_os_poderes_invertidos_reprovam():
    """30/12: com a linha do splprot fora do lugar, o guerreiro de nivel 1 saiu com os do 10, 15 e 21, sem os do 1"""
    mau = humano(["UVFI03", "UVFI04", "UVFI07", "UVFI06", "UVFI06", "UVFI06"], [(278, 4, 0)])
    assert len(p.conferir("humano", 1, mau, mau)) == 3
    assert len(p.conferir("humano", 1, humano(["UVFI01"] * 4), humano(["UVFI01"] * 4))) == 3


def test_raca_sem_o_poder_novo_reprova():
    for nome, falta in (("kobold", "poder da raca"), ("bugbear", "poder da raca"), ("orc", "vigor incansavel")):
        x = ficha(nome)
        x["prontas"], x["efeitos"] = x["prontas"][1:], [e for e in x["efeitos"] if e[0] != 208]
        assert [e.split(":")[0] for e in p.conferir(nome, 1, x, ficha(nome, noite=True))] == [falta]


def test_cada_traco_separado_da_raca_se_aplica_em_quem_e_dela():
    gente = [("orc", 1), ("humano", 1), ("pixie", 1)]
    puras = [x for _, x in p.fases(gente) if "ApplySpellRES" in x]
    todas = [x for _, x in p.fases(gente, {"uvrorc": ["uvtrc035", "uvtrc089"], "uvrpix": ["uvtrc004"]}) if "ApplySpellRES" in x]
    assert len(puras) == 2 and len(todas) == 5 and [x for x in todas if x in puras] == puras
    assert all(f"{p.v.MARCA}0" in x for x in todas[:3]) and "UVTRC035" in todas[1] and f"{p.v.MARCA}2" in todas[4] and "UVTRC004" in todas[4]
