"""testes do missoes_exclusivas.py: sem jogo, com conversas e roteiros montados aqui"""
import struct

import missoes_exclusivas as m

DE = {10: 1, 11: 1, 20: 2, 30: 3}


def g(var, op, n, nega=False):
    return var, (op, n, nega)


def lugar(nome, exige=(), poe=None, solta=(), diz=()):
    return nome, frozenset(exige), poe or {}, set(solta), set(diz)


def pares(lugares):
    return {(f["missao"], f["onde"], f["tipo"]) for f in m.fechos(lugares, DE)}


def test_duas_missoes_que_se_excluem():
    assert pares([lugar("gaelan", [g("lado", "=", 0)], {"lado": 1}, diz=[10]), lugar("bodhi", [g("lado", "=", 0)], {"lado": 2}, diz=[20])]) == {(1, "bodhi", "exclui"), (2, "gaelan", "exclui")}


def test_missao_que_anda_ou_acaba_sozinha_nao_e_perda():
    assert pares([lugar("comeca", [g("v", "=", 0)], {"v": 1}, diz=[10]), lugar("acaba", [g("v", "=", 1)], {"v": 2}, diz=[11])]) == set()


def test_quem_devolve_o_valor_desfaz_o_fecho_mesmo_que_seja_zero():
    vale = [lugar("missao", [g("vale", "=", 1, True)], diz=[10]), lugar("ida", [g("vale", "=", 0)], {"vale": 1})]
    assert pares(vale) == {(1, "ida", "escolha")}
    assert pares([*vale, lugar("volta", (), {"vale": 0})]) == set()  # 27/12: 14 missoes do BG acusadas por engano na ida ao Vale


def test_volta_que_nunca_pode_acontecer_nao_conta():
    assert pares([lugar("missao", [g("v", "=", 0)], diz=[10]), lugar("fecha", (), {"v": 5}), lugar("volta", [g("v", "=", 3)], {"v": 0})]) == {(1, "fecha", "escolha")}


def test_missao_que_anda_em_varios_passos_nao_fecha_no_primeiro():
    anda = [lugar("fim", [g("v", "=", 4)], diz=[10]), lugar("p1", [g("v", "=", 0)], {"v": 1}), lugar("p2", [g("v", "=", 1)], {"v": 2}), lugar("p4", [g("v", "=", 2)], {"v": 4})]
    assert pares(anda) == set()  # 27/12: a irma do Anomen e o julgamento da Jaheira saiam como fechados
    assert pares([*anda, lugar("mata", (), {"v": 9})]) == {(1, "mata", "escolha")}


def test_conversa_que_grava_e_continua_ate_a_missao_nao_fecha():
    """27/12: Balthazar, Marlowe e Jaheira gravam 'ja falei' na primeira fala e so escrevem no diario mais adiante"""
    ce, cr, ac = ['Global("A","GLOBAL",0)'], ['Global("A","GLOBAL",0)'], ['SetGlobal("A","GLOBAL",1)']
    livre = {"x": m.ler_dlg(conversa([(0, 1, 0), (1, 1, -1)], [(4, 0, -1, 0, b"X", 1), (0x18, 10, -1, -1, b"", 0)], ce, cr, ac))}
    presa = {"x": m.ler_dlg(conversa([(0, 1, 0), (1, 1, -1)], [(4, 0, -1, 0, b"X", 1), (0x1A, 10, 0, -1, b"", 0)], ce, cr, ac))}
    for conversas, fecha in ((livre, 0), (presa, 1)):  # presa: a resposta do diario ainda exige A=0, que acabou de virar 1
        assert len(m.fechos(list(m.lugares_dlg(conversas)), DE, m.seguidor(conversas))) == fecha


def test_um_lugar_sem_condicao_mantem_a_missao_viva():
    assert pares([lugar("a", [g("v", "=", 0)], diz=[10]), lugar("b", (), diz=[11]), lugar("fecha", (), {"v": 5})]) == set()


def test_variavel_somada_nao_se_julga():
    assert pares([lugar("a", [g("v", "=", 0)], diz=[10]), lugar("fecha", (), {"v": 5}), lugar("soma", (), solta=["v"])]) == set()


def test_condicoes_da_conversa():
    c = m.condicoes_dlg('Global("A","GLOBAL",1) !GlobalGT("B","GLOBAL",2) OR(2) Global("C","GLOBAL",1) Dead("x") Global("D","LOCALS",1) GlobalLT("E","GLOBAL",9)')
    assert c == {g("a", "=", 1), g("b", ">", 2, True), g("e", "<", 9)}


def test_acoes_da_conversa():
    assert m.acoes_dlg('SetGlobal("A","GLOBAL",3) IncrementGlobal("B","GLOBAL",1) SetGlobal("L","LOCALS",1) AddJournalEntry(77,QUEST) SetGlobalTimer("T","GLOBAL",5)') == ({"a": 3}, {"b"}, {77})


OBS = '0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'


def acao(n, fim):
    return f"AC\n{n}OB\n{OBS}OB\n{OBS}OB\n{OBS}{fim} AC\n"


def test_bloco_de_roteiro():
    tr = lambda n, v, nega, var: f'TR\n{n} {v} {nega} 0 0 "{var}" "" OB\n{OBS}TR\n'
    b = "SC\nCR\nCO\n" + tr(16399, 1, 1, "GLOBALA") + tr(0x4089, 2, 0, "") + tr(16399, 7, 0, "GLOBALB") + tr(16436, 7, 0, "GLOBALC") + tr(16437, 4, 0, "GLOBALD") \
        + "CO\nRS\nRE\n100" + acao(30, '0 0 0 0 0"GLOBALA" ""') + acao(173, '55 0 0 0 0"" ""') + "RE\nRE\n100" + acao(109, '1 0 0 0 0"GLOBALZ" ""') + "RE\nRS\nCR\nSC\n"
    assert list(m.blocos_bcs(b)) == [(frozenset({g("a", "=", 1, True), g("d", "<", 4)}), {"a": 0}, set(), {55}), (frozenset({g("a", "=", 1, True), g("d", "<", 4)}), {}, {"z"}, set())]


def test_nome_com_rs_dentro_nao_corta_o_bloco():
    b = f'SC\nCR\nCO\nTR\n16399 1 0 0 0 "GLOBALPERSON" "" OB\n{OBS}TR\nCO\nRS\nRE\n100' + acao(30, '2 0 0 0 0"GLOBALPERSON" ""') + "RE\nRS\nCR\nSC\n"
    assert list(m.blocos_bcs(b)) == [(frozenset({g("person", "=", 1)}), {"person": 2}, set(), set())]


def conversa(estados, respostas, ce, cr, ac):
    """estados [(1a, quantas, condicao)], respostas [(bandeira, entrada, condicao, acao, conversa, estado)]"""
    corpo, tab, ini = b"", [], 0x34
    oe = ini
    corpo += b"".join(struct.pack("<iIIi", 0, *e) for e in estados)
    orr = ini + len(corpo)
    corpo += b"".join(struct.pack("<Iiiii8sI", f, 0, j, c, a, d, s) for f, j, c, a, d, s in respostas)
    for ts in (ce, cr, ac):
        o = ini + len(corpo)
        base, t = o + 8 * len(ts), b""
        idx = b""
        for x in ts:
            idx += struct.pack("<II", base + len(t), len(x))
            t += x.encode()
        corpo += idx + t
        tab.append((o, len(ts)))
    return b"DLG V1.0" + struct.pack("<10I", len(estados), oe, len(respostas), orr, *tab[0], *tab[1], *tab[2]) + bytes(4) + corpo


def test_a_condicao_anda_de_fala_em_fala_e_so_fica_a_comum():
    ce = ['Global("A","GLOBAL",0) Global("B","GLOBAL",1)', 'Global("A","GLOBAL",0)']
    d = conversa([(0, 1, 0), (1, 1, 1), (2, 1, -1)], [(0, 0, -1, -1, b"X", 2), (0, 0, -1, -1, b"X", 2), (0x1C, 10, -1, 0, b"", 0)], ce, [], ['SetGlobal("A","GLOBAL",1)'])
    assert list(m.lugares_dlg({"x": m.ler_dlg(d)})) == [("x.dlg fala 2 resposta 1", frozenset({g("a", "=", 0)}), {"a": 1}, set(), {10})]


def test_ultimo_capitulo():
    xs = [lugar("a", [g("chapter", "<", 4)], diz=[10]), lugar("b", [g("chapter", "=", 6)], diz=[11]), lugar("c", (), diz=[20])]
    assert m.capitulos(xs, DE) == {1: 6}
