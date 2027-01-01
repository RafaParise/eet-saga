import provar_pergaminho_controle as c


def test_medida():
    assert c.medida((4, True), (3, False)) == "valeu" and c.medida((4, True), (4, True)) == "não valeu"
    assert c.medida((4, False), (4, False)).startswith("sem medida") and c.medida((0, True), (0, True)).startswith("sem medida")
    assert c.medida((4, True), (3, True)).startswith("estranho")  # gastou e não levantou
    assert c.medida((4, True), (4, False), 0) == "valeu" and c.medida((4, True), (4, True), 0) == "não valeu"  # a magia forçada não usa pergaminho (01/01: dizia "estranho")


def test_so_acusa_o_jogo_com_o_controle_de_pe():
    r = dict.fromkeys([x[0] for x in c.MEDIDAS], "não valeu")
    assert c.veredito(r)[0] == 2 and c.veredito({**r, "forca-seis": "valeu"})[0] == 2  # a magia forçada não é o caminho do jogador
    assert c.veredito({**r, "seis": "valeu"})[0] == 1
    assert c.veredito({**r, "seis": "valeu", "ela": "estranho: x"})[0] == 2
    assert c.veredito({**r, "corpo": "valeu"})[0] == 0 and c.veredito({**r, "ela": "valeu"})[0] == 0


def test_cada_medida_mata_grava_age_e_grava_com_o_mouse_longe():
    lua, ps = c.lua((456, 402)), c.passos()
    assert lua.count("SaveGame") == 2 * len(c.MEDIDAS) and lua.count("OnLButtonPressed") == 3 and lua.count("ReallyForceSpellRES") == 1 and "Kill(\\\"" not in lua and 'Kill("' not in lua
    for n, (nome, le, _, alvo) in enumerate(c.MEDIDAS, 1):
        assert lua.index(f"morto{n}.") < lua.index(f"retrato{n}.") < lua.index(f"age{n}.") < lua.index(f"gravou{n}.")
        i = ps.index(f"log:UVREF.age{n}[.]")
        assert ps[i - 1] == c.LONGE and ps.index(f"saves:{nome}-antes,1") < i < ps.index(f"saves:{nome},1")
        if le:
            k = ps.index(alvo, i)
            assert ps.index(f"ponteiro:{nome}-mira") < k and ps[k + 2] == c.LONGE
