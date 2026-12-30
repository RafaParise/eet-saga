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
    return {"raca": r.RACAS[nome][1], "vida": (0, p.VIDA + x["vida_nivel_1"]), "efeitos": ef, "prontas": [], "itens": []}


SEM_BOTAO = ["orc", "goblin", "hobgoblin", "kobold", "gnoll", "bugbear", "meio-ogro", "ogro"]


@pytest.mark.parametrize("nome", SEM_BOTAO)
def test_a_ficha_certa_passa(nome):
    assert p.conferir(nome, 1, ficha(nome), ficha(nome, noite=True)) == []


@pytest.mark.parametrize("nome", [n for n in SEM_BOTAO if r.grande(r.dados()[n])] + ["minotauro"])
def test_grande_sem_o_preco_do_tamanho_reprova(nome):
    erros = p.conferir(nome, 1, ficha(nome, tamanho=False), ficha(nome, True, False))
    assert {e.split(":")[0] for e in erros} >= {"CA natural", "sol de dia", "sol de noite"}
