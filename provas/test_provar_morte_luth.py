import provar_morte_luth as m


def ficha(**k):
    return {"xp": 100000, "lado": 0x11, "nivel": 7, "reputacao": 12, "paginas": 9, "itens": set(), "globais": {}} | k


def test_julga_cada_caso():
    log = "UVREF bate."
    bom = ficha(xp=44000, lado=0x13, reputacao=1, itens={"UVCARTA1"}, globais={"uvluthm": 9})
    assert m.julgar("nunca", {"antes": ficha(), "depois": bom}, log) == []
    assert len(m.julgar("nunca", {"antes": ficha(), "depois": ficha()}, log)) == 5
    assert m.julgar("uma", {"antes": ficha(), "depois": bom | {"itens": {"UVCARTA2", m.DO_VALE}}}, log) == [f"{m.DO_VALE} ficou com a equipe"]
    assert m.julgar("para", {"antes": ficha(), "depois": ficha(globais={"uvluthj": 2})}, log) == []
    assert m.julgar("para", {"antes": ficha(), "depois": ficha(globais={"uvluthx": 3, "uvluthj": 1})}, log)
    assert m.julgar("nunca", {"antes": ficha(), "depois": bom | {"globais": {"uvluthm": 9, "uvluthj": 2}}}, log) == ["a pagina 'Baixei a arma' entrou, e ninguem parou"]
    calmo, olhou = {"antes": ficha(), "depois": ficha(globais={"uvluthj": 2})}, log + " UVREF PRAZO 3 1" * 4 + " UVREF presos. UVREF PRAZO 0 2"
    assert m.julgar("presos", calmo, olhou) == []
    assert "Labirinto" in m.julgar("presos", calmo, log + " UVREF PRAZO 3 1" * 3 + " UVREF PRAZO 0 2 UVREF presos.")[0]
    assert m.julgar("presos", calmo, log + " UVREF presos.")[0].startswith("SEM PROVA")
    assert m.julgar("moco", {}, log + " UVREF fim de jogo 1") == [] and m.julgar("moco", {}, log + " UVREF fim de jogo 0")
    assert m.julgar("nunca", {}, "")[0].startswith("SEM PROVA")


def test_o_roteiro_de_cada_caso_se_monta():
    for c in m.CASOS:
        assert m.lua(c).count("{") == m.lua(c).count("}") and "UVREF.bate[.]" in " ".join(m.passos(c))


def test_moco_espera_a_tela_de_fim():
    """o filme da morte passa antes da tela: a prova o pula, espera o sinal e so entao fotografa"""
    p = m.passos("moco")
    assert p.index("foto:filme") < p.index("pula:UVREF.fim.de.jogo.1") < p.index("foto:acabou")
    assert sum("worldDeathStr" in x for _, x in m.fases("moco")) > 1 and not any("worldDeathStr" in x for _, x in m.fases("nunca"))
