import provar_interface_conversa as i


def test_culpado_e_o_caso_em_que_a_partida_parou():
    log = "UVREF caso nada.\nUVREF caso leve.\n"
    assert i.culpado(log, []) == ("leve", ["nada"]) and i.culpado(log + "UVREF fim\n", []) == (None, ["nada", "leve"]) and i.culpado("", []) == (None, [])


def test_cada_caso_tem_o_ingrediente_e_duas_conversas():
    casos = list(i.INGREDIENTES)
    f = i.fases(casos)
    assert len(f) == 3 + 3 * len(casos) and "Chapter" not in f[0][1]
    assert "HideGUI" in f[2 + 3 * casos.index("esconde")][1] and "CutScene" not in f[2 + 3 * casos.index("nada")][1]
    assert all(f"UVREF.caso.{c}[.]" in " ".join(i.passos(casos)) for c in casos) and "%d" not in i.lua(casos)
