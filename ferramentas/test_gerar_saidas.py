import struct

import gerar_saidas as g

VOLTA = 'SetGlobal("KickedOut","LOCALS",1)\nEscapeAreaMove("AR0406",1,2,S)'


def dlg(falas):
    """falas = [(strref, acao)], uma resposta por fala"""
    n = len(falas)
    os_, ot = 0x34, 0x34 + 16 * n
    oa = ot + 32 * n
    txt, tab, e, t = b"", b"", b"", b""
    for i, (ref, a) in enumerate(falas):
        a = a.encode()
        e += struct.pack("<4I", ref, i, 1, 0xFFFFFFFF)
        t += struct.pack("<5I8sI", 4 | 8, 0, 0, 0, i, b"", 0)
        tab += struct.pack("<II", oa + 8 * n + len(txt), len(a))
        txt += a
    return b"DLG V1.0" + struct.pack("<11I", n, os_, n, ot, oa, 0, oa, 0, oa, n, 0) + e + t + tab + txt


def item(acao, texto="Adeus.", **k):
    return {"fala": "x:0", "texto": texto, "marcas": [g.marca(acao)], "conserta": [{"antes": "EscapeArea()", "depois": VOLTA, **k}]}


FALA = {1: "Ola.", 2: "Adeus.", 3: "Adeus mesmo."}.get


def test_conserta_pelo_texto_mesmo_com_a_fala_noutro_numero():
    a = "LeaveParty()\nEscapeArea()"
    for falas in ([(2, a), (1, "NoAction()")], [(1, "NoAction()"), (3, a), (2, a)]):
        d = g.Dlg(dlg(falas))
        assert g.consertar(d, [item(a)], FALA) == []
        n = g.Dlg(d.bytes())
        acoes = {ref: n.acao(ts[0])[1] for _e, ref, ts in n.estados()}
        assert VOLTA in acoes[2] and acoes[1] == "NoAction()"
        assert 3 not in acoes or acoes[3] == a  # a outra fala com a mesma acao fica como era
        assert g.sem_volta(n, [item(a)], FALA) == []


def test_fala_que_nao_existe_ou_acao_mudada_acusa():
    assert g.consertar(g.Dlg(dlg([(1, "EscapeArea()")])), [item("EscapeArea()")], FALA)
    assert g.consertar(g.Dlg(dlg([(2, "Enemy()\nEscapeArea()")])), [item("EscapeArea()")], FALA)


def test_antes_do_conserto_a_conferencia_reprova():
    assert g.sem_volta(g.Dlg(dlg([(2, "EscapeArea()")])), [item("EscapeArea()")], FALA)


def test_saida_de_quem_fala_nao_mexe_na_do_outro():
    novo, n = g.troca('ActionOverride("Minsc",EscapeArea())\nEscapeArea()', [{"antes": "EscapeArea()", "depois": "X()"}])
    assert (novo, n) == ('ActionOverride("Minsc",EscapeArea())\nX()', 1)


def test_duas_acoes_na_mesma_linha_reprovam():  # o motor so roda a primeira
    a, junto = "LeaveParty()\nEscapeArea()", VOLTA.replace("\n", " ")
    assert g.juntas('ActionOverride("Minsc",EscapeAreaMove("AR0406",1,2,S))') == []
    assert g.consertar(g.Dlg(dlg([(2, a)])), [item(a, depois=junto)], FALA)
    assert g.sem_volta(g.Dlg(dlg([(2, "LeaveParty()\n" + junto)])), [item(a, depois=junto)], FALA)


def test_roteiro_sai_antes_de_largar_a_equipe():  # sem isto o DPLAYER2 abre a conversa de dispensa no meio da despedida
    eu = [{"depois": 'SetGlobal("KickedOut","LOCALS",1)\nChangeAIScript("",DEFAULT)\nEscapeAreaMove("AR0406",1,2,S)'}]
    t = 'SetGlobal("a","GLOBAL",1)\r\nLeaveParty()\r\n' + eu[0]["depois"]
    n = g.cedo(t, eu)
    assert n.index("ChangeAIScript") < n.index("LeaveParty") and g.cedo(n, eu) == n
    outro = [{"depois": 'ActionOverride("Dynaheir",ChangeAIScript("",DEFAULT))'}]
    n = g.cedo('ActionOverride("Dynaheir",LeaveParty())\nLeaveParty()', outro)
    assert n.startswith('ActionOverride("Dynaheir",ChangeAIScript("",DEFAULT))\n') and "\nChangeAIScript" not in n


def test_anomen_apagado_em_ar0505_reprova_e_na_ordem_passa():
    apaga = 'AC\n111OB\n0 0 ""OB\n0 0 0 0 0"" "" AC\n111OB\n0 0 "Anomen"OB\n0 0 ""OB\n0 0 0 0 0"" "" AC\n'
    vai = 'AC\n111OB\n0 0 ""OB\n0 0 0 0 0"" "" AC\n225OB\n0 0 "Anomen"OB\n0 0 ""OB\n0 0 0 0 0"AR0903" "" AC\n'
    assert len(g.anomen_some(apaga)) == 2
    assert g.anomen_some(vai) == []
    assert len(g.anomen_some(vai + apaga[3:])) == 1


def test_cada_leva_so_leva_as_suas_e_sem_leva_vao_todas():
    l = [{"fala": "a:1", "leva": 1450}, {"fala": "b:2", "leva": 1540}]
    assert [x["fala"] for x in g.da_leva(l, "1540")] == ["b:2"] and g.da_leva(l, None) == l


def test_conversa_do_override_nao_abre_os_arquivos_do_jogo(tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "override/SKIE.DLG").write_bytes(b"x")
    assert g.conversas(tmp_path)("skie.dlg") == b"x"  # sem chitin.key na pasta: abrir o resto falharia


def test_duas_falas_iguais_sao_consertadas_de_uma_vez():
    a = "LeaveParty()\nEscapeArea()"
    d = g.Dlg(dlg([(2, a), (2, a)]))
    assert g.consertar(d, [item(a), item(a)], FALA) == []
    n = g.Dlg(d.bytes())
    assert all(VOLTA in n.acao(ts[0])[1] for _e, _r, ts in n.estados())
