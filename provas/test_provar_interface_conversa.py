import provar_interface_conversa as i


def test_culpado_e_o_caso_em_que_a_partida_parou():
    log = "UVREF caso nada.\nUVREF caso leve.\n"
    assert i.culpado(log, []) == ("leve", ["nada"]) and i.culpado(log + "UVREF fim\n", []) == (None, ["nada", "leve"]) and i.culpado("", []) == (None, [])


def test_cada_caso_tem_o_ingrediente_e_duas_conversas():
    casos = list(i.INGREDIENTES)
    f = i.fases(casos)
    de = lambda c: next(x for _, x in f if f"'caso {c}.'" in x)  # noqa: E731
    assert "Chapter" not in f[0][1] and all(sum(f"'caso {c}.'" in x for _, x in f) == 1 for c in casos)
    assert "HideGUI" in de("esconde") and "CutScene" not in de("nada")
    assert all(f"UVREF.caso.{c}[.]" in " ".join(i.passos(casos)) for c in casos) and "%d" not in i.lua(casos)
