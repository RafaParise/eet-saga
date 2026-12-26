import cenas_frageis as c

CENA = 'IF\n  True()\nTHEN\n  RESPONSE #100\n    CutSceneId(Player1)\n    Wait(1)\n    ActionOverride("OHNETTIN",StartDialogNoSet(Player1))\nEND\n'


def test_o_ettin():
    velho, novo = '\n  !Dead("OHNETTIN")\n  See([PC])\n', '\n  Detect("OHNETTIN")\n  See([PC])\n'
    assert c.frageis({"x": CENA}, [("cap", "cap", velho, "x", "")]) == [(1, "cap", "x", "OHNETTIN")]  # o roteiro original, que prendia
    assert not c.frageis({"x": CENA}, [("cap", "cap", novo, "x", "")])
    assert not c.frageis({"x": CENA}, [("ohnettin", "ohnettin", velho, "x", "")])  # o dono do roteiro esta vivo


def test_o_que_nao_e_fragil():
    assert c.fim(CENA) == "OHNETTIN"
    assert c.fim(CENA.replace("END\n", "    EndCutSceneMode()\nEND\n")) is None
    assert c.fim(CENA.replace("END\n", '    StartCutSceneEx("y",FALSE)\nEND\n')) is None
    assert not c.frageis({"x": CENA.replace("Wait(1)", 'CreateCreature("OHNETTIN",[1.2],S)')}, [("a", "a", "", "x", "")])
    assert not c.frageis({"x": CENA.replace("OHNETTIN", "Player2")}, [("a", "a", "", "x", "")])


def test_quem_chama_criou():
    assert not c.frageis({"x": CENA}, [("a", "a", "", "x", 'CreateCreature("ohnettin",[1.2],S)')])


def test_forca_da_pergunta():
    for cond, forca in (('Dead("OHNETTIN")', 0), ('!See("OHNETTIN")', 0), ('!Dead("ohnettin")', 1), ('!StateCheck("OHNETTIN",STATE_REALLY_DEAD)', 1), ('InMyArea("OHNETTIN")', 2), ('Range("OHNETTIN",10)', 2)):
        assert c.pergunta(f"  {cond}\n", "OHNETTIN") == forca, cond
