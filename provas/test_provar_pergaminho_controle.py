import provar_pergaminho_controle as c


def test_medida():
    assert c.medida((4, True), (3, False)) == "valeu" and c.medida((4, True), (4, True)) == "não valeu"
    assert c.medida((4, False), (4, False)).startswith("sem medida") and c.medida((0, True), (0, True)).startswith("sem medida")
    assert c.medida((4, True), (3, True)).startswith("estranho")  # gastou e não levantou


def test_so_acusa_o_jogo_com_o_controle_de_pe():
    r = dict.fromkeys([x[0] for x in c.MEDIDAS], "não valeu")
    assert c.veredito(r)[0] == 2
    assert c.veredito({**r, "lua-seis": "valeu"})[0] == 2  # o Lua não é o caminho do jogador
    assert c.veredito({**r, "mouse-seis": "valeu"})[0] == 1
    assert c.veredito({**r, "mouse-seis": "valeu", "mouse-ela": "estranho: x"})[0] == 2
    assert c.veredito({**r, "mouse-ela": "valeu"})[0] == 0


def test_cada_medida_mata_grava_aperta_e_grava():
    lua, ps = c.lua((456, 402)), c.passos()
    assert lua.count("SaveGame") == 2 * len(c.MEDIDAS) and lua.count("OnLButtonPressed") == 1 and ps.count(c.BOTAO) == 3
    for n, (nome, _, quem, alvo) in enumerate(c.MEDIDAS, 1):
        assert lua.index(f"morto{n}.") < lua.index(f"retrato{n}.") < lua.index(f"aperto{n}.") < lua.index(f"gravou{n}.")
        i = ps.index(f"log:UVREF.aperto{n}[.]")
        assert ps.index(f"saves:{nome}-antes,1") < i < ps.index(f"ponteiro:{nome}-mira") < ps.index(alvo, i) < ps.index(f"saves:{nome},1")
