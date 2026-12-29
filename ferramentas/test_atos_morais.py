"""test_atos_morais.py - o que pesa hoje, o que passa em branco e a conta de quem perde sem troca (P331 e P333)"""
import atos_morais as a
import ganhos_por_lado as p


def test_pesos_dos_dois_formatos():
    assert a.pesos('SetGlobal("X","GLOBAL",1) ReputationInc(-2) IncrementGlobalOnceEx("GLOBALEvil_1","GLOBALGood",-1)') == [("ReputationInc", -2), ("conta Good", -1)]
    assert a.pesos('ReputationInc(-1 0 0 0 0"" "") Continue()') == [("ReputationInc", -1)]
    assert a.pesos('IncrementGlobal("Goodies","GLOBAL",1)') == []


def conversa(resposta, acoes="", ea=128, alinhamento=0x11, ha_saida=True):
    saida = [("", "Adeus.", "", None)] if ha_saida else []
    g = {("x", 0): ["", "Olá.", [("", resposta, acoes, ("x", 1)), *saida]], ("x", 1): ["", "Guardas!", [("", "", "Enemy()", None)]]}
    fs = {"x": {"nome": "X", "ea": ea, "geral": 1, "classe": 1, "alinhamento": alinhamento, "peso": 0, "conversa": "x"}}
    return a.em_branco(g, {"x": ("BG2", {"x"})}, fs)


def test_atacar_quem_nao_e_inimigo():
    r = conversa("Prepare-se para morrer!")["ameaca e ataca"]
    assert r[0][:2] == ("BG2", "x f0 r1") and "não era inimigo" in r[0][4]
    assert not conversa("Prepare-se para morrer!", ea=255), "ja era inimigo"
    assert not conversa("Prepare-se para morrer!", alinhamento=0x13), "e mau: a coluna KILL_EVIL vale 0"
    assert not conversa("Prepare-se para morrer!", "ReputationInc(-1)"), "ja pesa"
    assert not conversa("Que belo dia."), "sem ato"


def test_so_e_ato_quando_havia_escolha():
    assert not a.escolheu_a_luta({("x", 1): ["", "", [("", "", "Enemy()", None)]]}, [("", "Morra!", "", ("x", 1)), ("", "Calma!", "", ("x", 1))], ("", "Morra!", "", ("x", 1))), "as duas acabam em luta: quem ataca e ele"
    assert not conversa("Você quer morrer?"), "pergunta"


def test_roubo_anunciado_e_nao_falado():
    assert conversa("Vamos te roubar.")["rouba"] and not conversa("Eu não roubei nada de você, espírito."), "falar de roubo nao e roubar"


def test_quem_perde_sem_troca():
    m = p.medir({'AddexperienceParty(6000) GiveItemCreate("ring12",Player1,1,0,0)', "GiveGoldForce(300)"})
    assert m == {"experiencia": 1000, "item": 1, "ouro": 300}
    conv = {"so_perde": {"bom18": m, "mau10": {"ouro": 300}, "mau1": m}, "troca": {"bom18": {"item": 1}, "mau10": {"ouro": 50}, "mau1": {"item": 1}}}
    r = p.perdas(conv)
    assert ("so_perde", "mau10", {"experiencia": 1000, "item": 1}, {}) in r and ("troca", "mau10", {"item": 1}, {"ouro": 50}) in r and len(r) == 2


def test_recompensa_que_o_roteiro_da_depois():
    linhas = ['a.bcs b1 IF Global(GLOBALUV_AJUDOU,1) See(#21,0) THEN AddexperienceParty(6000 0 0 0 0"" "") GiveItemCreate(#21,1 0 0 0 0"ring12" "")',
              'a.bcs b2 IF !Global(GLOBALUV_AJUDOU,1) THEN AddexperienceParty(600 0 0 0 0"" "")', 'a.bcs b3 IF Global(GLOBALOUTRA,1) THEN AddexperienceParty(600 0 0 0 0"" "")']
    r = p.roteiros_fechados(linhas, {"mau10": {"GLOBALUV_AJUDOU": {"1"}}, "bom18": {}})
    assert [b for b, _ in r["mau10"]] == ["a.bcs b1"] and r["mau10"][0][1] == {"experiencia": 1000, "item": 1} and not r["bom18"]
