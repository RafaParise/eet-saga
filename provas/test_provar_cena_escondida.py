import provar_cena_escondida as c


def test_julgar_os_quatro_desfechos():
    fala = "UVREF arma\nUVREF menu Push WORLD_DIALOG\nUVREF divida 1 true\n"
    assert c.julgar("UVREF arma\nUVREF fim")[0] == 2 and c.julgar("")[0] == 2
    assert c.julgar(fala + "UVREF divida 0 false\nUVREF depois da cena\nUVREF fim")[0] == 0
    assert c.julgar(fala + "UVREF depois da cena\nUVREF fim")[0] == 1
    s, diz = c.julgar(fala + "UVREF depois da cena\nUVREF despausa")
    assert s == 1 and "despausa" in diz
