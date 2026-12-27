import provar_ida_curta as c


def test_julga_pelo_que_o_roteiro_grava():
    assert c.julgar("x") == "SEM PROVA: a cena nao comecou"
    assert c.julgar("UVREF parte. PARTY_IN_ICEWIND_DALE,m_nValue=1") == "chegou"
    assert c.julgar("PARTY_IN_ICEWIND_DALE,m_nValue=1 UVREF parte. UVLUGAR,m_nValue=129") == "PAROU: no lugar de passagem, capitulo nao gravado"
    mem = "=== 1\nmodo 0x1016e | em pausa 01\n" * 3
    assert c.julgar("UVREF parte. UVLUGAR,m_nValue=130 PARTY_IN_ICEWIND_DALE,m_nValue=1", mem) == "PAROU: em pausa dentro da cena, na taverna"
    assert c.julgar("UVREF parte. PARTY_IN_ICEWIND_DALE,m_nValue=1", mem + "=== 4\n| em pausa 00\n") == "chegou"
    assert c.julgar("UVREF parte. PARTY_IN_ICEWIND_DALE,m_nValue=1", mem.replace("0x1016e", "-0x1")) == "chegou"


def test_escape_do_comeco_ao_fim_ou_so_dois():
    assert c.passos()[c.passos().index("log:UVREF.parte[.]"):].count("tecla:Escape") == 2
    p = c.passos(1.0)
    assert p[p.index("log:UVREF.parte[.]"):].count("tecla:Escape") == 57
    assert "IDSHCUT1" in c.lua() and "SPWI123" not in c.lua()
