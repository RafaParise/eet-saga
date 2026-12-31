import biografias as b

BOM = "Baeloth, os Fossos Negros e a família."


def test_acha_o_fato_perdido_o_erro_que_volta_e_o_texto_grande():
    f = {"X": [["drow", "Baeloth"]]}
    assert not list(b.faltas({"X": BOM}, f))
    assert len(list(b.faltas({"X": BOM}, {"X": [["pai", "Gorion"]]}))) == 1
    assert len(list(b.faltas({"X": BOM + " Mithal"}, f))) == 1
    assert len(list(b.faltas({"X": BOM + "a" * b.CABE}, f))) == 1
    assert len(list(b.faltas({}, f))) == 4
    assert len(list(b.faltas({"X": BOM + " Najim"}, f))) == 1
    assert len(list(b.faltas({"OBBLADE": BOM}, {"OBBLADE": []}))) == 1


def test_as_seis_do_rafael_estao_inteiras():
    assert b.main() == 0
