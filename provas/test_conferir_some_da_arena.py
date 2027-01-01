import conferir_some_da_arena as c

BAF = """IF
  IsActive(Myself)
  !Global("IwIHidden","LOCALS",0)
THEN
  RESPONSE #100
    Deactivate(Myself)
END

IF
  Allegiance(Myself,NEUTRAL)
THEN
  RESPONSE #100
    DestroySelf()
END

IF
  See([PC])
THEN
  RESPONSE #100
    Attack([PC])
    Deactivated()
END

IF
  NumTimesTalkedTo(0)
  See([PC])
THEN
  RESPONSE #100
    StartDialogueNoSet([PC])
END

IF
  OR(2)
    Die()
    StateCheck(Myself,STATE_REALLY_DEAD)
THEN
  RESPONSE #100
    DestroySelf()
END
"""


def test_acha_quem_se_desliga_e_quem_espera_conversa_e_pula_neutro_morto_e_ataque():
    assert c.suspeitos(BAF) == [(["Deactivate(Myself)"], 'IsActive(Myself) & !Global("IwIHidden","LOCALS",0)'),
                                (["espera conversa"], "NumTimesTalkedTo(0) & See([PC])")]


def test_hostil_de_verdade_conta():
    baf = "IF\n  Allegiance(Myself,ENEMY)\n  HPPercentLT(Myself,10)\nTHEN\n  RESPONSE #100\n    EscapeArea()\nEND\n"
    assert c.suspeitos(baf) == [(["EscapeArea()"], "Allegiance(Myself,ENEMY) & HPPercentLT(Myself,10)")]


def test_cada_motivo_e_de_luta_que_existe():
    import provar_chefes_armas as pca
    import provar_sozinho as ps
    quem = {q for v in ps.LUTAS.values() for q in v[2]} | {q for v in pca.CHEFES.values() for q in v[3]}
    assert {q for q, _ in c.LIDO} <= quem
    assert all(c.LIDO.values())
