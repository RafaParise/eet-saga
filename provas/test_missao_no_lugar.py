"""missao_no_lugar.py: diálogos de mentira no formato do WeiDU; nenhum texto do jogo."""
import missao_no_lugar as m

DLG = """
IF ~ NumTimesTalkedTo(0)
~ THEN BEGIN 0 // from:
  SAY #1
  IF ~~ THEN REPLY #2 GOTO 1
  IF ~~ THEN REPLY #3 GOTO 2
  IF ~~ THEN REPLY #4 GOTO 4
END

IF ~~ THEN BEGIN 1 // from: 0.0
  SAY #5
  IF ~~ THEN DO ~JoinParty()
~ EXIT
END

IF ~~ THEN BEGIN 2 // from: 0.1
  SAY #6
  IF ~~ THEN DO ~SetGlobal("Foi","GLOBAL",1)
EscapeArea()
~ EXIT
END

IF ~ False()
~ THEN BEGIN 3 // from:
  SAY #7
  IF ~~ THEN DO ~EscapeArea()
~ EXIT
END

IF ~~ THEN BEGIN 4 // from: 0.2
  SAY #8
  IF ~~ THEN DO ~ActionOverride("Minsc",EscapeArea())
~ EXIT
END
"""


def test_cada_fim_no_seu_lugar():
    assert [(e, f) for e, _, f, _ in m.fins(DLG)] == [("2", "some"), ("3", "some"), ("4", "fica")]  # o 4 manda OUTRO embora


def test_estado_que_ninguem_abre_nao_conta():
    assert m.alcancaveis(DLG) == {"0", "1", "2", "4"}


def test_ir_a_estalagem_nao_e_sumir():
    assert m.fim('EscapeAreaMove("BG2301",1,2,S)') == "muda" and m.fim("Enemy() EscapeArea()") == "inimigo" and m.fim("") == "fica"


def test_quem_some_sem_veredito_reprova():
    x = lambda d, e: dict(dialogo=d, saidas=[dict(estado=e, fim="some")])
    assert m.sem_veredito([x("XAN", "3"), x("XAN", "99"), x("NOVO", "1"), x("BDGLINT", "5"), x("AERIE25A", "1")]) == ["XAN 99", "NOVO 1"]


def test_acha_quem_e_mandado_embora_por_outro():
    t = {".baf": {"BG1600": 'ActionOverride("Eldoth",EscapeArea())\nActionOverride("Guarda",EscapeArea())\nActionOverride("Eldoth",EscapeAreaMove("X",1,1,S))'}, ".d": {}}
    assert m.por_outros(t, {"ELDOTH"}) == [("BG1600", "ELDOTH", "EscapeArea()")]
