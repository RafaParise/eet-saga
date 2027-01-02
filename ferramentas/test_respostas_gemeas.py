"""a varredura acha o caminho que esquece a anotacao ou a marca, e cala onde a diferenca e de proposito"""
import struct

import respostas_gemeas as g

Q, A7, A5 = 'SetGlobal("Know","GLOBAL",1)', "AddJournalEntry(7,QUEST)", "AddJournalEntry(5,QUEST)"


def r(texto, destino=None, acao="", cond="", dlg="d"):
    return {"texto": texto, "cond": cond, "acao": acao, "diario": None, "fim": destino is None, "dlg": dlg, "fala": destino or 0}


def so(c, **k):
    return [(i, j, [g.nome(x) for x in f]) for i, j, f in g.faltas(c, **k)]


JORIL = [(1, "True()", [r(10, 1), r(11, 2), r(12)]), (2, "", [r(20, 3, Q + "\n" + A7), r(21, 4), r(22)]), (3, "", [r(30, 3, Q + "\n" + A7), r(31, 4), r(32)]), (4, "", []), (5, "", [r(50, 3)])]


def test_um_caminho_esquece():
    assert so(JORIL) == [(4, 0, ["diario 7", "know=1"])]
    assert so(JORIL, lida=lambda v: False) == [(4, 0, ["diario 7"])]  # marca que ninguem de fora le: so o diario
    assert so(JORIL, fora=lambda v: True) == [(4, 0, ["diario 7"])]


def test_mesmo_texto_e_mesma_marca():
    kerish = [(1, "True()", [r(9, 1), r(8, 2), r(7, 3)]), (2, "", [r(20, 4), r(1)]), (3, "", [r(20, 4), r(1)]), (4, "", [r(20, 4, A7), r(1)]), (5, "", [])]
    assert [x[:2] for x in so(kerish)] == [(1, 0), (2, 0)]
    beorn = [(1, 'Global("Talk","GLOBAL",0)', [r(2, 1, 'SetGlobal("Talk","GLOBAL",1)\n' + A5), r(3, 2, 'SetGlobal("Talk","GLOBAL",1)')]), (4, "", []), (5, "", [])]
    assert so(beorn) == [(0, 1, ["diario 5"])]
    beorn[0] = (1, 'NumTimesTalkedTo(0)\r\n!Global("Talk","GLOBAL",1)', beorn[0][2])
    assert so(beorn) == [(0, 1, ["diario 5"])]


def test_cala_quando_e_de_proposito():
    c = [list(x) for x in JORIL]
    c[4][2] = [r(50, 3, cond='Global("Know","GLOBAL",1)')]
    assert so(c) == []  # a resposta so aparece para quem ja sabe
    c[4][2] = [r(50, 3)]
    c[1][2][1] = r(21, 4, Q + "\n" + A7)
    c[2][2][1] = r(31, 4, Q + "\n" + A7)
    assert so(c) == []  # todo caminho ate ela ja anotou
    escolha = [(1, "True()", [r(1, 1, 'SetGlobal("N","GLOBAL",1)'), r(2, 1, 'SetGlobal("N","GLOBAL",2)'), r(3, 1, 'SetGlobal("N","GLOBAL",2)')]), (2, "", [])]
    assert so(escolha) == []  # outro valor da mesma variavel e escolha


def test_recuo():
    c = [(1, "True()", [r(1, 1, Q), r(2, None, 'SetGlobal("Know","GLOBAL",2)')]), (2, "", [])]
    assert g.recuos(c) == [(0, 0, "know", 1, 2)]
    c[0][2][0]["cond"] = 'GlobalLT("Know","GLOBAL",1)'
    assert g.recuos(c) == []


def test_le_o_arquivo():
    acao = (Q + "\n").encode()
    b = b"DLG V1.0" + struct.pack("<11I", 1, 0x34, 1, 0x44, 0x64, 0, 0x64, 0, 0x64, 1, 0) + struct.pack("<IIIi", 77, 0, 1, -1)
    b += struct.pack("<5I8sI", 1 | 4 | 16, 88, 99, 0, 0, b"OUTRA", 6) + struct.pack("<II", 0x6C, len(acao)) + acao
    (texto, cond, (x,)), = g.conversa(b)
    assert (texto, cond, x["texto"], x["dlg"], x["fala"], x["fim"]) == (77, "", 88, "outra", 6, False)
    assert {g.nome(m) for m in g.marcas(x)} == {"know=1", "diario 99"}
    assert g.conversa(b"") == []
