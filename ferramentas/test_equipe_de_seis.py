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


def _ef(op, p1, p2=0, dura=60, dados=(0, 0), alvo=1, rec=""):
    return op, alvo, p1, p2, dura, dados, rec


def test_poder_ativado_vale_pelas_rodadas_em_que_dura():
    forte = {18: (1, 2), 22: (4, 10)}
    con = {18: 4, 22: 6}
    # 2 usos de 60 s cobrem as 2 lutas do dia: vale inteiro; em 6 lutas, vale um terco
    defesa = [(2, 5, [_ef(86, 50), _ef(87, 50), _ef(88, 50), _ef(89, 50)])]
    assert e.ativados(defesa, 5, 2, 1, forte, con)["fis"] == 50
    assert abs(e.ativados(defesa, 5, 6, 1, forte, con)["fis"] - 50 / 3) < 1e-9
    # 30 s = as 5 rodadas de uma luta; a Forca sai da tabela do jogo, e a armadura que ele perde conta contra
    furia = e.ativados([(2, 5, [_ef(44, 4, 0, 30), _ef(10, 4, 0, 30), _ef(0, -2, 0, 30)])], 5, 2, 1, forte, con)
    assert (furia["acerto"], furia["dano"], furia["vida"], furia["armadura"]) == (3, 8, 10, -2)


def test_poder_ativado_de_dano_gasta_a_rodada_e_o_que_fere_o_dono_nao_conta():
    a = e.ativados([(2, 1, [_ef(12, 0, 4194304, 0, (4, 6), alvo=2)]), (1, 5, [_ef(12, 15, 134217728, 59)])], 5, 2, 3, {18: (1, 2)}, {18: 4})
    assert a["golpes"] == [14 * e.METADE] * 2
    area = e.ativados([(1, 4, [_ef(12, 0, 0, 0, (10, 4), alvo=2)])], 5, 2, 3, {18: (1, 2)}, {18: 4})
    assert area["golpes"] == [25 * 3 * e.METADE]


def test_enfraquecer_o_inimigo_nao_enfraquece_o_dono_e_a_cura_se_reparte_pelas_lutas():
    a = e.ativados([(1, 5, [_ef(73, -2, alvo=2), _ef(0, -2, alvo=2)]), (2, 1, [_ef(17, 10, 0, 0)])], 5, 4, 1, {18: (1, 2)}, {18: 4})
    assert a["dano"] == a["armadura"] == 0 and a["vida"] == 5


def test_poder_de_uma_hora_cobre_duas_lutas():
    marca = [(2, 5, [_ef(73, 3, 0, 300)])]
    assert e.ativados(marca, 1, 4, 1, {18: (1, 2)}, {18: 4})["dano"] == 3
    assert e.ativados(marca, 1, 8, 1, {18: (1, 2)}, {18: 4})["dano"] == 1.5


def test_golpe_que_se_gasta_soma_uma_vez_e_o_que_fica_soma_em_todo_golpe():
    p = [(3, 5, [_ef(248, 0, rec="X")])]
    uma = e.ativados(p, 5, 2, 1, {18: (1, 2)}, {18: 4}, lambda r: (9, True))
    toda = e.ativados(p, 5, 2, 1, {18: (1, 2)}, {18: 4}, lambda r: (9, False))
    assert (uma["solto"], uma["dano"], toda["solto"], toda["dano"]) == (2.7, 0, 0, 9)


def test_a_classe_sem_kit_recebe_o_uso_pela_porta_da_classe(monkeypatch):
    magias = {"porta": [(326, 0, 7, 9, "dentro"), (326, 0, 8, 9, "outra")], "dentro": [(171, 0, 0, 9, "marca")], "outra": [(171, 0, 0, 9, "alheio")]}
    monkeypatch.setattr(e.mc, "efeitos_spl", lambda d, n: magias.get(d, []))

    class J:
        class l:  # noqa: E742
            ler = staticmethod(lambda nome, ext: nome)

        tab = staticmethod(lambda clab: {"A": {"1": "AP_PORTA", "2": "GA_RETO", "5": "AP_PORTA"}})
        vale = staticmethod(lambda p2, p1, classe, kit, nivel: p2 == 7)
    assert e.usos_do_dia(J, "x", 4) == {"marca": 1, "reto": 1} and e.usos_do_dia(J, "x", 5)["marca"] == 2


def test_trocar_linhas_tira_as_do_2190_e_as_trocadas_e_deixa_as_do_jogo():
    tab = {"A": {"1": "AP_UVST01A", "2": "****"}, "B": {"1": "GA_SPCL311"}, "C": {"5": "GA_spdwd02"}, "D": {"1": "AP_UVSTEALTH"}}
    e.trocar_linhas(tab, "ST", ["SPDWD02"], [{1: "GA_UVST01"}])
    assert tab == {"B": {"1": "GA_SPCL311"}, "D": {"1": "AP_UVSTEALTH"}, "NOVA0": {"1": "GA_UVST01"}}
