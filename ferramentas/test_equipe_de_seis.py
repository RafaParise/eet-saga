#!/usr/bin/env python3
"""A regua da equipe de 6 (P341) com gente inventada: iguais nao tem obrigatorio; um forte demais e obrigatorio; um fraco demais e morto; a cancao conta para os outros e custa a rodada de quem canta."""
import itertools

import equipe_de_seis as e

NADA = {}


def gente(kit, dano=10., vida=100., cancoes=NADA, classe="FIGHTER"):
    return {"kit": kit, "classe": classe, "nivel": 10, "dano": dano, "vida": vida, "golpes": 1, "por_golpe": 10., "acerto": .5, "cancoes": cancoes, "inimigo": 10, "ca": 0}


def grupo(n=12):
    return [gente(f"K{i}") for i in range(n)]


def test_iguais_ninguem_obrigatorio_nem_morto():
    _, t, g = e.julgar(grupo())
    assert len({m["kit"] for m in t}) == 6
    assert all(s > .999 and c > .999 for k, (s, c) in g.items() if k.startswith("K"))


def test_forte_demais_e_fraco_demais():
    _, t, g = e.julgar(grupo() + [gente("FORTE", 40, 200), gente("FRACO", 1, 10)])
    assert "FORTE" in {m["kit"] for m in t} and g["FORTE"][0] < e.FOLGA and g["FORTE"][1] == 1
    assert g["FRACO"][1] < e.FOLGA and g["FRACO"][0] == 1


def test_a_busca_acha_o_mesmo_que_tentar_todas():
    ms = [gente(f"K{i}", 3 + 7 * i % 11, 40 + 13 * i % 97) for i in range(11)] + [gente("B", 2, 60, {"x": {"acerto": 2, "dano": 2, "armadura": 2, "ataque": 0}}, "BARD")]
    todas = max(e.forca(list(t)) for t in itertools.combinations(ms, 6))
    assert abs(e.melhor(ms)[0] - todas) < 1e-6 * todas


def test_cancao_custa_a_rodada_de_quem_canta():
    c = {"acerto": 0, "dano": 5, "armadura": 0, "ataque": 0}
    cinco = grupo(5)
    # cinco golpes, cada um com 5 a mais e metade acertando = 12,5; o bardo que daria 10 lutando canta, o que daria 20 luta
    assert abs(e.forca(cinco + [gente("B", 10, 100, {"x": c})]) - (62.5 * 600) ** .5) < 1e-6
    assert abs(e.forca(cinco + [gente("B", 20, 100, {"x": c})]) - (70 * 600) ** .5) < 1e-6


def test_obrigatorio_so_se_for_em_todos_os_cenarios():
    x = lambda s, c: (None, 1, 0, [], {"A": (s, c)}, [])  # noqa: E731
    sem, mortos = e.resumo([x(.5, .9), x(.99, .94)])
    assert max(sem["A"][1]) > e.FOLGA and mortos == {"A": .94}
    assert e.resumo([x(.5, .9), x(.6, .96)])[1] == {}
