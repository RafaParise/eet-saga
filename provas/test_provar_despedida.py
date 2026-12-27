import provar_despedida as d


def test_quem_sai_e_como():
    por = d.lua("012", False, False)
    tela = d.lua("", False, True)
    assert por.count("SPWI123") == 3 and 'ActionOverride("KIVAN",LeaveParty())' in por and "ReformParty" not in por
    assert "SPWI123" not in tela and "OnReformPartyButtonClick" in tela and "uvTira(5)" in tela and 'LeaveParty())' not in tela
    assert d.julgar("").startswith("SEM") and d.julgar("UVREF sai. UVREF falas 0.") == "NAO ABRIU" and d.julgar("UVREF sai. UVREF anda 1. UVREF falas 1.") == "abriu sozinha"
    assert d.julgar("UVREF sai. UVREF anda 0. UVREF falas 1.") == "abriu quando o protagonista andou"
