import contagens_de_mortes as c


def test_pedido_so_conta_minimo_de_duas_mortes():
    assert c.pedido("globalgt", 11, False) == 12 and c.pedido("global", 20, False) == 20
    assert c.pedido("globallt", 3, True) == 3 and c.pedido("global", 1, False) == 0 and c.pedido("globalgt", 0, False) == 0


def julga(pede, ha, cria=None, poe=None, soma=None, por_roteiro=None):
    v = pede[0]
    return c.medir([(v, "global", pede[1], "area")], soma or {}, poe or {}, cria or {}, c.collections.Counter(orc=ha), c.collections.Counter(por_roteiro or {}), {"orc": {"orcfic"}}, {"orcrot": {"orcfic"}})


def test_falta_justo_e_folga():
    assert julga(("sprite_is_deadorc", 5), 4)[0][0] == "FALTA"
    assert julga(("sprite_is_deadorc", 5), 5)[0][0] == "JUSTO"
    assert julga(("sprite_is_deadorc", 5), 6)[0][0] == "folga"
    assert julga(("sprite_is_deadorc", 5), 0, cria={"orcfic": {"x"}})[0][0] == "folga"


def test_contador_de_roteiro_so_vale_quando_quem_soma_morre():
    assert julga(("orcs_mortos", 3), 0, soma={"orcs_mortos": {"orcrot"}}, por_roteiro={"orcrot": 2})[0][0] == "FALTA"
    assert julga(("orcs_mortos", 3), 0, soma={"orcs_mortos": {"orcrot", c.VIVO}}, por_roteiro={"orcrot": 2}) == []
