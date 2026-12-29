import provar_volta_curta as c


def test_quem_chama_e_o_que_se_le():
    n = lambda d, g=False: c.lua(d, g).count("SPWI123")  # noqa: E731
    assert (n("012"), n("0"), n("12"), n("")) == (3, 1, 2, 0) and "MINSC4" in c.lua("", True) and "MINSC4" not in c.lua("0", False)
    assert c.julgar("") .startswith("SEM PROVA") and c.julgar("UVREF parte. FROM_IWD_PARTY_GOLD,m_nValue=0") == "passou"
    assert c.julgar("FROM_IWD_PARTY_GOLD,m_nValue=0 UVREF parte. UVLUGAR,m_nValue=129") == "TRAVOU: a cena nao acabou; chegou ao lugar de passagem sim"


def test_morto():
    """com --morto ele cai na taverna, antes da cena; sem a opcao ninguem morre"""
    x = c.lua("", False, "IWTOEET", False, 1)
    assert x.count("Kill(Myself)") == 1 and x.index("na taverna.") < x.index("Kill(Myself)") < x.index("uvLog('morto.')") < x.index("uvLog('parte.')") and "Kill(" not in c.lua("", False)


def test_morto_longe():
    x = c.lua("", False, "IWTOEET", False, 2, True, 'ActionOverride(Player1,ReallyForceSpellRES("bdresurr",Player2))')
    assert x.index("MoveToArea('ID1000')") < x.index("Player2,Kill(Myself)") < x.rindex("MoveToArea('ID1006')") < x.index("uvLog('morto.')") < x.index("bdresurr") < x.index("uvLog('parte.')")
    assert c.julgar("UVREF parte.", True).startswith("CAIU") and c.julgar("", True).startswith("CAIU") and c.julgar("").startswith("SEM PROVA")
