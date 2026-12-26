from blocos_perdidos import acao, historia, julga, nomes_ids, separa

V = 'OB 0 0 0 0 0 0 0 0 0 0 0 0 ""OB '
IDS = nomes_ids("30 SetGlobal(S:Name*,S:Area*,I:Value*)\n7 CreateCreature(S:NewObject*,P:Location*,I:Face*)\n113 ForceSpell(O:Target,I:Spell*Spell)\n")


def compila(n, num, a="", b=""):
    return f'{n}{V}{V}{V}{num} 0 0 0 0"{a}" "{b}"'


def test_global_tem_ob_no_meio():
    assert acao(compila(30, 3, "GLOBALPorta"), IDS) == ("SetGlobal", "GLOBALPORTA", "3")
    assert acao(compila(30, 1, "LOCALSGrito"), IDS) == ("SetGlobal", "LOCALSGRITO", "1")


def test_luta_nao_conta():
    assert historia("16399 0 => " + compila(113, 4905) + " | " + compila(7, 14, "GORBAT5"), IDS) == [("CreateCreature", "GORBAT5", "")]


def test_separa():
    assert separa("GLOBALPorta") == ("GLOBAL", "PORTA")
    assert separa("AR6005TailSlap") == ("AR6005", "TAILSLAP")


def test_julga():
    x = ("SetGlobal", "GLOBALPORTA", "1")
    assert julga("A.BCS", x, {x: {"A.BCS"}}, {}) == "mesmo"
    assert julga("A.BCS", x, {x: {"B.BCS"}}, {"PORTA": {"C.DLG"}}) == "outro"
    assert julga("A.BCS", x, {}, {"PORTA": {"C.DLG"}}) == "sumiu"
    assert julga("A.BCS", x, {}, {}) == "ninguem lê"
    y = ("SetGlobal", "LOCALSGRITO", "1")
    assert julga("A.BCS", y, {y: {"B.BCS"}}, {"GRITO": {"A.BCS"}}) == "sumiu"
