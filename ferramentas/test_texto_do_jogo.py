"""testes do texto_do_jogo.py: sem jogo, com roteiro e conversa montados aqui"""
import struct

import texto_do_jogo as t
from test_missoes_exclusivas import OBS, acao

A, G = {30: "SetGlobal", 49: "Kill"}, {0x400F: "Global"}


def bloco(nega=0, fim=""):
    return f'CR\nCO\nTR\n{0x400F} 2 {nega} 0 0 "GLOBALOBRA" "" OB\n{OBS}TR\nCO\nRS\nRE\n100' + acao(30, '1 0 0 0 0"GLOBALOBRA" ""') + fim + "RE\nRS\nCR\n"


def test_roteiro_com_ob_dentro_do_nome_nao_corta():
    ls = list(t.linhas_bcs("x", "SC\n" + bloco() + "SC\n", A, G))
    assert ls == ['x.bcs b1 IF Global(GLOBALOBRA,2) THEN SetGlobal(1 0 0 0 0"GLOBALOBRA" "")']



def test_nome_com_rs_dentro_nao_corta_a_condicao():
    """CRUSADERS, PERSON: o corte e' a LINHA RS, nunca as letras; antes sumia dali em diante, calado"""
    x, = t.linhas_bcs("x", "SC\n" + bloco().replace("GLOBALOBRA", "GLOBALCRUSADERS") + "SC\n", A, G)
    assert x == 'x.bcs b1 IF Global(GLOBALCRUSADERS,2) THEN SetGlobal(1 0 0 0 0"GLOBALCRUSADERS" "")'


def test_condicao_negada_e_acao_desconhecida_saem_no_texto():
    x, = t.linhas_bcs("x", "SC\n" + bloco(1, acao(999, '0 0 0 0 0"" ""')) + "SC\n", A, G)
    assert "IF !Global(" in x and "999(" in x


def test_objeto():
    assert t.objeto('0 0 0 0 0 0 0 0 21 0 0 0 [-1.-1.-1.-1] "" ') == "#21" and t.objeto('0 0 0"fulano"') == "fulano" and t.objeto("") == ""


def test_conversa_com_diario_e_destino():
    ac = b"EscapeArea()"
    cab = 52
    est, resp, tab = cab, cab + 16, cab + 16 + 64
    d = b"DLG V1.0" + struct.pack("<10I", 1, est, 2, resp, tab, 0, tab, 0, tab, 1) + struct.pack("<I", 0)
    d += struct.pack("<iIIi", 0, 0, 2, -1)
    d += struct.pack("<Iiiii8sI", 1 | 4 | 8 | 16, 1, 2, -1, 0, b"", 0) + struct.pack("<Iiiii8sI", 0, 0, 0, -1, -1, b"OUTRO", 7)
    d += struct.pack("<II", tab + 8, len(ac)) + ac
    assert list(t.linhas_dlg("x", d, ["Oi", "Tchau", "Anotei"].__getitem__)) == [
        "x.dlg f0 IF  DIZ Oi", "x.dlg f0 r1 IF  RESP Tchau FAZ EscapeArea() VAI FIM DIARIO Anotei", "x.dlg f0 r2 IF  RESP  FAZ  VAI outro f7"]
    assert list(t.linhas_dlg("x", b"", str)) == []
