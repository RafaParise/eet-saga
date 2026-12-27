import provar_cena_escondida as c


def test_julgar_os_quatro_desfechos():
    fala = "UVREF viaja\nUVREF menu Push WORLD_DIALOG\nUVREF divida 1 true\n"
    assert c.julgar("UVREF viaja\nUVREF fim")[0] == 2 and c.julgar("")[0] == 2
    assert c.julgar(fala + "UVREF divida 0 false\nUVREF depois da cena\nUVREF fim")[0] == 0
    assert c.julgar(fala + "UVREF depois da cena\nUVREF fim")[0] == 1
    s, diz = c.julgar(fala + "UVREF depois da cena\nUVREF despausa")
    assert s == 1 and "despausa" in diz
    assert c.julgar("UVREF ERRO x\n" + fala + "UVREF divida 0 false\nUVREF fim")[0] == 2
    s, diz = c.julgar(fala + "UVREF divida 0 false\nUVREF depois da cena\nUVREF despausa")
    assert s == 2 and "nao e a trava" in diz
