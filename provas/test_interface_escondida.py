import interface_escondida as i


def r(*acoes):
    return "IF\n  True()\nTHEN\n  RESPONSE #100\n" + "".join(f"    {a}\n" for a in acoes) + "END\n"


def test_os_tres_destinos_e_a_cena_chamada():
    t = {"boa": r("HideGUI()", "Wait(1)", "UnhideGUI()", "StartDialogNoSet(Player1)"), "ma": r("HideGUI()", "Wait(1)", 'ActionOverride("X",StartDialogNoSet(Player1))', "UnhideGUI()"),
         "aberta": r("FadeToColor([0.0],0)", "HideGUI()"), "chama": r("HideGUI()", 'StartCutSceneEx("ma2",FALSE)'), "ma2": r("StartDialogueNoSet(Player1)"),
         "chama2": r("HideGUI()", 'StartCutScene("Fim")'), "fim": r("Wait(1)", "UnhideGUI()"), "so-mostra": r("UnhideGUI()", "StartDialogNoSet(Player1)")}
    d = {n: q for n, q, _ in i.casos(t, t)}
    assert d == {"boa": "certo", "ma": "CONVERSA", "aberta": "ABERTO", "chama": "CONVERSA", "chama2": "certo"}
