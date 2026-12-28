"""testes do prazos_das_missoes.py: sem jogo, com conversas e roteiros montados aqui"""
import collections

import prazos_das_missoes as p
from test_missoes_exclusivas import OBS, acao


def r(gatilho="", faz="", para=None, estado=0):
    return 0, 0, gatilho, faz, para, estado


def test_vencido_de_dois_jeitos_e_nao_vencido():
    assert p.vencidos('GlobalTimerExpired("A","GLOBAL") !GlobalTimerExpired("B","GLOBAL") !GlobalTimerNotExpired("C","GLOBAL") GlobalTimerNotExpired("D","GLOBAL")') == {"a", "c"}


def test_so_acao_inteira_conta_como_perda():
    assert p.perdas('SetGlobal("Kill","GLOBAL",1) LeaveParty() EscapeAreaMove("X",1,1,0) SetLeavePartyDialogueFile()') == {"SAI", "SOME"}


def test_a_perda_pode_estar_varias_falas_adiante_e_em_outra_conversa():
    c = {"kivanj": ([(0, 1, 'GlobalTimerExpired("Kivan","GLOBAL")'), (1, 1, None)], [r(para="fim", estado=0), r('GlobalTimerExpired("Outro","GLOBAL")')]),
         "fim": ([(0, 2, None)], [r(faz="LeaveParty()"), r(para="kivanj", estado=0)]),
         "kivan": ([(0, 1, None)], [r(faz='SetGlobalTimer("Kivan","GLOBAL",FIVE_DAYS) RealSetGlobalTimer("Z","GLOBAL",99999)')])}
    poe, vence = p.das_conversas(c, {"five_days": 36000})
    assert dict(poe) == {"kivan": {(36000, "kivan.dlg fala 0")}}
    assert vence == {"kivan": {"kivanj.dlg fala 0": {"SAI"}}, "outro": {"kivanj.dlg fala 1 resposta 1": set()}}
    t = p.tabela(poe, vence)
    assert [(x["prazo"], x["dias"], x["perde"]) for x in t] == [("kivan", [5.0], ["SAI"])] and p.tabela(poe, vence, dias=6) == []


def test_roteiro_compilado():
    tr = lambda n, nega, var: f'TR\n{n} 0 {nega} 0 0 "{var}" "GLOBAL" OB\n{OBS}TR\n'
    bloco = lambda g, a: "CR\nCO\n" + g + "CO\nRS\nRE\n100" + a + "RE\nRS\nCR\n"
    t = "SC\n" + bloco(tr(0x4040, 0, "MORTE"), acao(49, '0 0 0 0 0"" ""')) + bloco(tr(0x4040, 1, "MORTE"), acao(115, '72000 0 0 0 0"GLOBALMORTE" ""')) + "SC\n"
    poe, vence = collections.defaultdict(set), collections.defaultdict(dict)
    p.dos_roteiros({"x": t}, {"kill": 49, "setglobaltimer": 115}, {"globaltimerexpired": 0x4040, "globaltimernotexpired": 0x4041}, poe, vence)
    assert dict(poe) == {"morte": {(72000, "x.bcs")}} and list(vence["morte"].values()) == [{"MORRE"}]


def test_prazo_com_rs_no_nome():
    t = f'SC\nCR\nCO\nTR\n{0x4040} 0 0 0 0 "PERSON" "GLOBAL" OB\n{OBS}TR\nCO\nRS\nRE\n100' + acao(49, '0 0 0 0 0"" ""') + "RE\nRS\nCR\nSC\n"
    poe, vence = collections.defaultdict(set), collections.defaultdict(dict)
    p.dos_roteiros({"x": t}, {"kill": 49, "setglobaltimer": 115}, {"globaltimerexpired": 0x4040, "globaltimernotexpired": 0x4041}, poe, vence)
    assert list(vence["person"].values()) == [{"MORRE"}]


def test_ids():
    assert p.ids("IDS V1.0\n0x4040 GlobalTimerExpired(S:Name*,S:Area*)\n36000 FIVE_DAYS\n") == {"globaltimerexpired": 0x4040, "five_days": 36000}
