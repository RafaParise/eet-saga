import provar_morte_luth as m


def ficha(**k):
    return {"xp": 90000, "lado": 0x11, "nivel": 8, "reputacao": 12, "paginas": 9, "itens": set(), "globais": {}} | k


def test_julga_cada_caso():
    log = "UVREF bate."
    bom = ficha(xp=20000, lado=0x13, reputacao=1, itens={"UVCARTA1"}, globais={"uvluthm": 9})
    assert m.julgar("nunca", {"antes": ficha(), "depois": bom}, log) == []
    assert len(m.julgar("nunca", {"antes": ficha(), "depois": ficha()}, log)) == 5
    assert m.julgar("uma", {"antes": ficha(), "depois": bom | {"itens": {"UVCARTA2", m.DO_VALE}}}, log) == [f"{m.DO_VALE} ficou com a equipe"]
    assert m.julgar("para", {"antes": ficha(), "depois": ficha(globais={"uvluthj": 2})}, log) == []
    assert m.julgar("para", {"antes": ficha(), "depois": ficha(globais={"uvluthx": 3, "uvluthj": 1})}, log)
    assert m.julgar("moco", {}, log + " SPRITE_IS_DEADUVLUTH1,m_nValue=1") == [] and m.julgar("moco", {}, log + " SPRITE_IS_DEADUVLUTH1,m_nValue=1 UVREF acabou?")
    assert m.julgar("nunca", {}, "")[0].startswith("SEM PROVA")


def test_o_roteiro_de_cada_caso_se_monta():
    for c in m.CASOS:
        assert m.lua(c).count("{") == m.lua(c).count("}") and "UVREF.bate[.]" in " ".join(m.passos(c))
