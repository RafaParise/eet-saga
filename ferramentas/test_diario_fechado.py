"""Final de conversa que não fecha o diário é acusado. Sem jogo."""
import struct

import diario_fechado as df


def conversa(*acoes):
    """um .dlg com um estado e uma resposta por ação"""
    n, corpo = len(acoes), b"".join(a.encode() for a in acoes)
    os_, ot = 0x34, 0x34 + 16
    oa = ot + 32 * n
    ini = oa + 8 * n
    b = b"DLG V1.0" + struct.pack("<11I", 1, os_, n, ot, 0, 0, 0, 0, oa, n, 0) + struct.pack("<4I", 0, 0, n, 0)
    b += b"".join(struct.pack("<5I8sI", 4 | 8, 0, 0, 0, k, b"", 0) for k in range(n))
    for a in acoes:
        b += struct.pack("<II", ini, len(a))
        ini += len(a)
    return b + corpo


def test_so_o_final_sem_o_fecho_e_acusado():
    c = df.acoes(conversa('EraseJournalEntry(1)\r\nEnemy()', "Enemy()", 'SetGlobal("x","GLOBAL",1)'))
    assert len(c) == 3 and df.abertos(c, "Enemy()", ["EraseJournalEntry(1)"]) == (2, [(0, 1, ["EraseJournalEntry(1)"])])


def test_fecho_trocado_por_outro_mod_aparece():
    a = {"m #1": [["GRAVE", "ação", "A.DLG", "e", "EraseJournalEntry(7)\r\nEnemy()", "Enemy()"], ["GRAVE", "ação", "B.DLG", "e", "EraseJournalEntry(7)", "EraseJournalEntry(7)\r\nX()"]]}
    assert df.fecho_perdido(a) == {"A.DLG": "m #1"}
