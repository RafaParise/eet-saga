import provar_despedida as d


def test_quem_sai_e_como():
    por = d.lua("012", False, False)
    tela = d.lua("", False, True)
    assert por.count("SPWI123") == 3 and 'ActionOverride("KIVAN",LeaveParty())' in por and "ReformParty" not in por
    assert "SPWI123" not in tela and "OnReformPartyButtonClick" in tela and "uvSai('KIVAN')" in tela and 'LeaveParty())' not in tela
    conv = d.lua("", True, True, False, "MINSC")
    assert "uvSai('MINSC')" in conv and "uvSai('KIVAN')" not in conv
    luta, norte = d.lua("", True, True, False, "MINSC", "combate"), d.lua("", True, True, False, "MINSC", "norte")
    assert luta.index("CreateCreature('GNOLL')") < luta.index("uvSai('MINSC')") < luta.index("uvLog('luta ") < luta.index("Kill(NearestEnemyOf(Player1))") and "ID1000" in norte and "GNOLL" not in norte
    assert d.julgar("UVREF sai. UVREF luta 1. UVREF anda 1. UVREF falas 1.", "combate") == "ABRIU NO MEIO DA LUTA" and d.julgar("UVREF sai. UVREF luta 0. UVREF anda 1. UVREF falas 1.", "combate") == "abriu sozinha"
    assert d.julgar("").startswith("SEM") and d.julgar("UVREF sai. UVREF falas 0.") == "NAO ABRIU" and d.julgar("UVREF sai. UVREF anda 1. UVREF falas 1.") == "abriu sozinha"
    assert d.julgar("UVREF sai. UVREF escolha 1[KIVANM] UVREF falas 0.").startswith("SEM") and d.julgar("UVREF sai. UVREF vaga 5 -1 [] UVREF falas 0.").startswith("SEM")
    assert d.julgar("UVREF sai. UVREF escolha 1[KIVANM] UVREF tirou KIVAN da casa 4 UVREF falas 0.") == "NAO ABRIU"
    assert d.julgar("UVREF sai. UVREF anda 0. UVREF falas 1.") == "abriu quando o protagonista andou"
