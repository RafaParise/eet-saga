import provar_morte_luth as m


def ficha(**k):
    return {"xp": 100000, "lado": 0x11, "nivel": 7, "reputacao": 12, "paginas": 9, "itens": {m.DO_VALE}, "globais": {}} | k


def pronta(caso, x, log):
    """o julgamento com a cena montada, que e o caso comum"""
    if "antes" in x:
        x = x | {"antes": x["antes"] | {"globais": {"chapter": 7, "uvvoltou1": 1} | x["antes"]["globais"]}}
    return m.julgar(caso, x, log)


def test_julga_cada_caso():
    log = "UVREF bate."
    bom = ficha(xp=44000, lado=0x13, reputacao=1, itens={"UVCARTA1"}, globais={"uvluthm": 9})
    assert pronta("nunca", {"antes": ficha(), "depois": bom}, log) == []
    assert len(pronta("nunca", {"antes": ficha(), "depois": ficha()}, log)) == 5
    assert pronta("uma", {"antes": ficha(), "depois": bom | {"itens": {"UVCARTA2", m.DO_VALE}}}, log) == [f"{m.DO_VALE} ficou com a equipe"]
    assert pronta("para", {"antes": ficha(), "depois": ficha(globais={"uvluthj": 2})}, log) == []
    assert pronta("para", {"antes": ficha(), "depois": ficha(globais={"uvluthx": 3, "uvluthj": 1})}, log)
    assert pronta("nunca", {"antes": ficha(), "depois": bom | {"globais": {"uvluthm": 9, "uvluthj": 2}}}, log) == ["a pagina 'Baixei a arma' entrou, e ninguem parou"]
    calmo, olhou = {"antes": ficha(), "depois": ficha(globais={"uvluthj": 2})}, log + " UVREF PRAZO 3 1" * 4 + " UVREF presos. UVREF PRAZO 0 2"
    assert pronta("presos", calmo, olhou) == []
    assert "Labirinto" in pronta("presos", calmo, log + " UVREF PRAZO 3 1" * 3 + " UVREF PRAZO 0 2 UVREF presos.")[0]
    assert pronta("presos", calmo, log + " UVREF presos.")[0].startswith("SEM PROVA")
    assert pronta("moco", {}, log + " UVREF fim de jogo 1") == [] and pronta("moco", {}, log + " UVREF fim de jogo 0")
    assert pronta("nunca", {}, "")[0].startswith("SEM PROVA")


def test_cena_que_o_jogo_nao_montou_e_sem_prova():
    """30/12/2026: o jogo engoliu 3 dos 4 comandos da cena, o velho nao apareceu e a prova culpou o castigo"""
    log, vazio = "UVREF bate.", {"antes": ficha(itens=set(), globais={"chapter": 0}), "depois": ficha(itens=set())}
    assert m.julgar("uma", vazio, log)[0].startswith("SEM PROVA: a cena")
    assert m.julgar("nunca", vazio, log)[0].startswith("SEM PROVA: a cena")
    sem_item = {"antes": ficha(itens=set(), globais={"chapter": 7, "uvvoltou1": 1}), "depois": ficha()}
    assert m.julgar("uma", sem_item, log)[0].startswith("SEM PROVA: a cena")
    assert not any("SEM PROVA" in x for x in m.julgar("nunca", sem_item, log))


def test_a_cena_se_repete_ate_o_jogo_confirmar():
    for c in ("para", "presos", "nunca", "uma", "xp"):
        espera = [x for _, x in m.fases(c) if "Infinity_GetScriptVarInt('Chapter') ~= 7" in x]
        assert len(espera) == 1 and "uvN = uvN - 1" in espera[0] and 'SetGlobal("Chapter","GLOBAL",7)' in espera[0]


def test_o_roteiro_de_cada_caso_se_monta():
    for c in m.CASOS:
        assert m.lua(c).count("{") == m.lua(c).count("}") and "UVREF.bate[.]" in " ".join(m.passos(c))


def test_moco_espera_a_tela_de_fim():
    """o filme da morte passa antes da tela: a prova o pula, espera o sinal e so entao fotografa"""
    p = m.passos("moco")
    assert p.index("foto:filme") < p.index("pula:UVREF.fim.de.jogo.1") < p.index("foto:acabou")
    assert sum("worldDeathStr" in x for _, x in m.fases("moco")) > 1 and not any("worldDeathStr" in x for _, x in m.fases("nunca"))
