import provar_volta_curta as c


def test_quem_chama_e_o_que_se_le():
    n = lambda d, g=False: c.lua(d, g).count("SPWI123")  # noqa: E731
    assert (n("012"), n("0"), n("12"), n("")) == (3, 1, 2, 0) and "MINSC4" in c.lua("", True) and "MINSC4" not in c.lua("0", False)
    assert c.julgar("") .startswith("SEM PROVA") and c.julgar("UVREF parte. PARTY_IN_ICEWIND_DALE,m_nValue=2") == "passou"
    assert c.julgar("PARTY_IN_ICEWIND_DALE,m_nValue=2 UVREF parte. UVLUGAR,m_nValue=129") == "TRAVOU: chegou ao lugar de passagem sim, a cena acabou nao"
