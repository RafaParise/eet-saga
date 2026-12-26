import provar_grafia_tempo as t


def dado(v):
    return {x: v for x in ["menu", "carregar", *t.AREAS]}


def test_le_as_medidas_do_log():
    assert t.ler("x UVREF medida menu 900\nUVREF medida BG2300 1200\n") == {"menu": 900, "BG2300": 1200}


def test_julga_melhora_piora_e_falta():
    assert t.julgar({"velha": [dado(1000)], "nova": [dado(500)]})[1:] == ([], [])
    assert "menu" in t.julgar({"velha": [dado(1000)], "nova": [dado(1200)]})[1]
    assert t.julgar({"velha": [dado(1000)] * 2, "nova": [dado(500), {}]})[2][0] == "menu"


def test_o_gancho_so_embrulha_o_da_prova():
    assert "return entra(onde)" in t.EXTRA and "return uvTick()" in t.EXTRA
