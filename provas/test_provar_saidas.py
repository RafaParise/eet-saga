"""provar_saidas.py sem jogo: cada regra com um caso que passa e um que tem de reprovar"""
import pytest

import provar_saidas as q
import saidas_p35 as s

FORA = 'LeaveParty() EscapeArea() ActionOverride("Minsc",EscapeArea())'


def test_conserto_troca_so_a_saida_de_quem_fala():
    assert q.consertar(FORA, [dict(antes="EscapeArea()", depois="FICA()")]) == 'LeaveParty() FICA() ActionOverride("Minsc",EscapeArea())'
    assert q.consertar(FORA, [dict(antes='ActionOverride("Minsc",EscapeArea())', depois="X()")]) == "LeaveParty() EscapeArea() X()"
    with pytest.raises(ValueError):
        q.consertar(FORA, [dict(antes="EscapeAreaDestroy(5)", depois="")])


def test_conversa_de_prova_guarda_texto_e_acoes():
    linhas = FORA.replace(") ", ")\r\n")
    (gat, ts, texto), = s.ler_dlg(q.conversa(77, linhas))
    assert (gat, texto, ts[0][1]) == ("True()", 77, linhas)
    with pytest.raises(ValueError):
        q.conversa(77, FORA)


def test_conserto_gravado_tem_uma_acao_por_linha():
    import json
    import re
    r = json.loads(s.RESPOSTAS.read_text(encoding="utf-8"))
    assert not [k for k, v in r.items() for c in v.get("conserta", []) if re.search(r"\)[ \t]+\w+\(", c["depois"])]


def julga(caso, dentro=(True, "AR0500"), la0=(), volta0=(), la1=None, volta1=None):
    e = dict(dentro=dentro, la0=la0, volta0=volta0, la1=la1, volta1=volta1)
    return q.julgar([caso], lambda _c, parada: e[parada])[0][0]


def test_antes_tem_de_sumir_e_depois_tem_de_voltar():
    la, volta = (False, "AR0406"), (True, "AR0406")
    assert julga("jaheira-antes") and not julga("jaheira-antes", la0=la, volta0=volta)
    assert julga("jaheira-depois", la0=la, volta0=volta) and not julga("jaheira-depois") and not julga("jaheira-depois", la0=la, volta0=la)
    assert julga("enterro-antes", la0=la, volta0=volta) and not julga("enterro-antes")  # o controle volta sem conserto


def test_sem_prova():
    assert julga("jaheira-antes", la0=None) is None and julga("jaheira-antes", dentro=(False, "AR0500")) is None and julga("jaheira-antes", dentro=()) is None
    ja = (False, "AR0903")
    assert julga("keldorn-antes", la0=(), la1=(), volta1=()) is None and julga("keldorn-antes", la0=ja, volta0=(True, "AR0903"), la1=(), volta1=()) is True


def test_rumo_segue_ate_a_volta():
    d = {"a": [("", [("", "", "a", 1), ("", "", "a", 2)], 0), ("", [("", "JoinParty()", "", 0)], 0), ("", [("", "", "", 0)], 0)]}
    assert q.rumo(d) == {("a", 0), ("a", 1)}


def test_visita_so_onde_a_prova_a_pede():
    vai = lambda c: "MoveToArea('AR4500')" in q.fases(c)[1][1] and "MoveToArea('AR5000')" in q.fases(c)[3][1]  # noqa: E731
    assert vai("aerie-depois") and vai("aerie-antes") and not vai("jaheira-depois")


def test_remendo_troca_so_a_acao_de_saida():
    d = q.conversa(77, 'SetGlobal("A","LOCALS",1)\nEscapeArea()')
    novo = 'SetGlobal("A","LOCALS",1)\nEscapeAreaMove("AR0406",1,2,S)'
    (gat, ts, texto), = s.ler_dlg(q.remendar(d, 0, novo))
    assert (gat, texto, ts[0][1], len(ts)) == ("True()", 77, novo, 1)
    for ruim, acoes in ((d, "A() B()"), (q.conversa(77, "JoinParty()"), novo)):
        with pytest.raises(ValueError):
            q.remendar(ruim, 0, acoes)


def test_remendar_deixa_quieta_a_copia_que_ja_tem_o_conserto():  # a candidata com o 1450, na bateria da EET (26/12): dava "nao tem saida"
    import struct
    acao = 'AddJournalEntry(1,INFO)\r\nSetGlobal("bd_mkhiin_join","global",1)'
    cab = 0x34
    d = b"DLG V1.0" + struct.pack("<11I", 1, cab, 1, cab + 16, cab + 48, 0, cab + 48, 0, cab + 48, 1, 0) + struct.pack("<4I", 1, 0, 1, 0xFFFFFFFF) + struct.pack("<5I8sI", 4 | 8, 0, 0, 0, 0, b"", 0) + struct.pack("<II", cab + 56, len(acao)) + acao.encode()
    assert q.remendar(d, 0, acao.replace("\r", "")) == d
    with pytest.raises(ValueError):
        q.remendar(d, 0, "EscapeArea()")


def test_quem_ja_saiu_fala_sozinho():
    tem = lambda c, x: any(x in y for _t, y in q.fases(c))  # noqa: E731
    assert tem("familia-depois", "KeldornLeave") and not tem("familia-depois", "StartDialogOverride") and tem("jaheira-depois", "StartDialogOverride")


def test_depois_pode_sair_do_jogo_ja_consertado(monkeypatch):
    antes, feita = "LeaveParty()\nEscapeArea()", 'ChangeAIScript("",DEFAULT)\nLeaveParty()\nEscapeAreaMove("AR0406",1,2,S)'
    r = {"jaheiraj:527": dict(marcas=[s.marca(antes)], conserta=[dict(antes="EscapeArea()", depois='EscapeAreaMove("AR0406",1,2,S)')])}
    monkeypatch.setattr(q, "saida_de", lambda l, _d, _f: (7, l))
    acao = lambda feito: s.ler_dlg(next(iter(q.montar(antes, ["jaheira-depois"], r, None, feito).values())))[0][1][0][1]  # noqa: E731
    assert acao(feita) == feita and "ChangeAIScript" not in acao(None)
    with pytest.raises(ValueError):
        acao(antes)


def test_quem_nunca_entrou_na_equipe_e_quem_some_por_roteiro():
    tudo = lambda c: " ".join(y for _t, y in q.fases(c))  # noqa: E731
    m, z = tudo("mkhiin-depois"), tudo("prazo-antes")
    assert "CreateCreature" not in m and "BD_Baeloth_Intro" in m and "uvEscolhe" in m and "StartDialogOverride" not in m
    assert z.index("AdvanceTime(30000)") < z.index("MoveToArea('AR0505')") < z.index("MoveToArea('AR0903')")
    assert julga("mkhiin-depois", dentro=(), la0=(False, "BD1000"), volta0=(True, "BD1000")) and julga("mkhiin-antes", dentro=())
    assert julga("jaheira-antes", dentro=()) is None and q.sozinho("prazo-antes") and not q.sozinho("jaheira-antes")


def test_primeiro_encontro_nao_entra_na_equipe():
    tudo = lambda c: " ".join(y for _t, y in q.fases(c))  # noqa: E731
    m, x = tudo("minscd-antes"), tudo("tiax-depois")
    assert "CreateCreature('MINSC') uvC:CreateCreature('DYNAHE')" in m and "SetNumTimesTalkedTo(1)" not in m and "StartDialogOverride" in m
    assert "homenzinho" in x and "StartDialogOverride" not in x and q.sozinho("tiax-antes") and not q.sozinho("skie-antes")
    assert julga("skie-depois", dentro=(), la0=(False, "BG2301"), volta0=(True, "BG2301")) and julga("skie-antes", dentro=())
    par = lambda v: q.julgar(["tiax-antes", "tiax-depois"], lambda c, x: {"dentro": (), "la0": (False, "BG2300"), "volta0": (v, "BG2300")}.get(x))[0][0]  # noqa: E731
    assert par(False) and not par(True) and julga("tiax-antes", dentro=(), la0=(False, "BG2300"), volta0=(False, "BG2300")) is None  # sozinho nao prova


@pytest.mark.parametrize("casos", ["mkhiin,prazo", "mkhiin-depois,prazo", "", ","])
def test_caso_que_nao_existe_nao_passa(casos, tmp_path, capsys):
    with pytest.raises(SystemExit) as e:
        q.main([str(tmp_path / "_prova-x"), str(tmp_path), "--casos", casos, "--so-comparar"])
    assert e.value.code == 2 and "mkhiin-depois" in capsys.readouterr().err


def test_a_pessoa_de_origem_nao_conta(monkeypatch):
    monkeypatch.setattr(q.pb, "local", lambda c, _n: c)
    assert q.escolher([(False, "BG0102", 0), (False, "BG2301", 1)], "Skie") == (False, "BG2301") and q.escolher([(False, "BG0102", 0)], "Skie") == ()
    assert q.escolher([(False, "BG0102", 0), (True, "BG2301", 1)], "Skie") == (True, "BG2301") and q.escolher([(False, "AR4500", 0)], "Hexxat") == (False, "AR4500")


def test_quem_nem_saiu_nao_conta_como_sumido():
    parado = {"dentro": (None, "BG2700"), "la0": (None, "BG2700"), "volta0": (None, "BG2700")}
    assert q.julgar(["montar-antes"], lambda c, x: parado[x])[0][0] is None
    assert q.julgar(["montar-antes"], lambda c, x: ())[0][0] is True
    assert q.julgar(["montar-depois"], lambda c, x: parado[x])[0][0] is False
