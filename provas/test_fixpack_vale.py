import fixpack_vale as f

TPH = r'''
// davaeorn nao fica hostil calado
COPY_EXISTING ~davaeorn.bcs~ ~override~ // davaeorn
  DECOMPILE_AND_PATCH BEGIN
    REPLACE_TEXTUALLY ~\(NumberOfTimesTalkedTo(0)\)~ ~\1 !StateCheck(Myself,CD)~
  END

COPY_EXISTING ~a.bcs~ ~override~
              ~b.bcs~ ~override~
  DECOMPILE_AND_PATCH BEGIN
    REPLACE_TEXTUALLY ~StateCheck(Myself,X)~ ~False()~
  END
COPY_EXISTING ~%x%.bcs~ ~override~
    REPLACE_TEXTUALLY ~a~ ~b~
COPY_EXISTING ~c.itm~ ~override~
    REPLACE_TEXTUALLY ~a~ ~b~
'''


def test_trocas():
    r = f.trocas(TPH)
    assert [(c, b) for c, b, _, _ in r] == [("davaeorn", ["davaeorn"]), (r[1][0], ["a", "b"])] and r[1][2:] == ("StateCheck(Myself,X)", "False()")


V, N = r"\(NumberOfTimesTalkedTo(0)\)", r"\1 !StateCheck(Myself,CD)"


def test_verdito():
    assert f.verdito("IF\n  NumberOfTimesTalkedTo(0)\nTHEN", V, N) == "VELHO"
    assert f.verdito("IF\n  NumberOfTimesTalkedTo(0)\n  !StateCheck(Myself,CD)\nTHEN", V, N) == "certo"
    assert f.verdito("IF\n  NumberOfTimesTalkedTo(0)\n  !StateCheck(Myself,CD)\nTHEN\nIF NumberOfTimesTalkedTo(0) THEN", V, N) == "VELHO"
    assert f.verdito("IF True() THEN", V, N) == "sumiu"
    assert f.verdito("IF False() THEN", "StateCheck(Myself,X)", "False()") == "certo"


def test_alternativa_e_grupo():
    assert f.regex(r"ForceSpell(\(\[PC\]\|LastTrigger\),X)").search("ForceSpell(LastTrigger,X)")


def test_nome_na_saga():
    assert f.da_saga("ar0127", "bgee") == "bg0127" and f.da_saga("ar0127", "bg2ee") == "ar0127" and f.da_saga("baldur", "bgee") == "baldur"
    assert f.texto_da_saga('Global("a","AR0127",1)', "bgee") == 'Global("a","bg0127",1)'


def test_novo_que_comeca_antes_e_palavra_inteira():
    v, n = r"ForceSpell(\(\[PC\]\|LastTrigger\),X)", r'CreateCreatureObject("a",Myself,0,0,0) ActionOverride("a",ReallyForceSpell(\1,X)) ActionOverride("a",DestroySelf())'
    novo = 'CreateCreatureObject("a",Myself,0,0,0)\n    ActionOverride("a",ReallyForceSpell(LastTrigger,X))\n ActionOverride("a",DestroySelf())'
    assert f.verdito(novo, v, n) == "certo" and f.verdito("ForceSpell([PC],X)", v, n) == "VELHO"
    assert f.verdito('ApplySpell("Branwen",S)', 'ApplySpell("Branwen",', r'SetGlobal("B","GLOBAL",1) \0') == "VELHO"
    assert f.verdito('SetGlobal("B","GLOBAL",1)\n ApplySpell("Branwen",S)', 'ApplySpell("Branwen",', r'SetGlobal("B","GLOBAL",1) \0') == "certo"


def test_capitulo_da_saga():
    assert f.texto_da_saga('GlobalGT("Chapter","GLOBAL",5)', "bg2ee") == 'GlobalGT("Chapter","GLOBAL",17)'


def test_espaco_variavel_e_linha_comentada():
    r = f.trocas("""COPY_EXISTING ~a.bcs~ ~override~
              //~b.bcs~ ~override~ // tirado
              ~c.bcs~ ~override~
  DECOMPILE_AND_PATCH BEGIN
    REPLACE_TEXTUALLY ~\\(X()\\)\\([ %TAB%%LNL%%MNL%%WNL%]+THEN\\)~ ~Y() \\2~
  END""")
    assert [b for _, b, _, _ in r] == [["a", "c"]]
    assert f.verdito("IF\n  X()\nTHEN", r[0][2], r[0][3]) == "VELHO" and f.verdito("IF\n  Y()\nTHEN", r[0][2], r[0][3]) == "certo"


def test_conserto_que_so_tira_um_pedaco():
    assert f.verdito("Dialog(X)", r"Fim()[ %TAB%]*\(Dialog\)", r"\1") == "certo"
    assert f.verdito("Fim() Dialog(X)", r"Fim()[ %TAB%]*\(Dialog\)", r"\1") == "VELHO"


def test_roteiro_vazio_nao_e_conserto():
    assert f.verdito(" // nada\n", "Fim()", "") == "vazio"
