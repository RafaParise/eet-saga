import collections

import tamanho_dos_monstros as t

PAG = '<table><tr><th> </th><th>Black</th><th>Brown</th></tr><tr><th>Size:</th><td>M (6&#x27;+ tall)</td><td>L (9&#x27;+ tall)</td></tr></table>'


def test_letras_e_quem_leva_o_dado_de_grandes():
    assert [t.letras(x) for x in ("L-H (10-20' long)", "Large (9'+)", "S to M (4' and taller)", "M (6'), some L (9')", "Special")] == ["L-H", "L", "S-M", "M-L", t.SEM]
    assert [t.grande(x) for x in ("L-H", "S-M", "M, L", t.SEM)] == ["sim", "não", "depende", "sem fonte"]


def test_ficha_por_coluna_e_raca_misturada(tmp_path, monkeypatch):
    monkeypatch.setattr(t, "GUARDA", tmp_path)
    (tmp_path / "bear.html").write_text(PAG, encoding="utf-8")
    assert t.tamanho("bear:Brown")[0] == "L" and "bear/ (Brown: L (9'+ tall))" in t.tamanho("bear:Brown")[1]
    monkeypatch.setattr(t, "MAPA", {103: ("", {104: "bear:Black", 105: "bear:Brown"}, "")})
    x = t.tabela({103: "BEAR"}, {104: "BEAR_BLACK", 105: "BEAR_BROWN"}, {103: collections.Counter({104: 2, 105: 3, 9: 1}), 7: collections.Counter({1: 4})})
    assert (x["raca"]["BEAR"]["tamanho"], x["raca"]["BEAR"]["grande"], x["raca"]["BEAR"]["sem_fonte"]) == ("misturada", "depende da classe", 1)
    assert x["classe"]["BEAR/BEAR_BLACK"]["grande"] == "não" and x["classe"]["BEAR/BEAR_BROWN"]["grande"] == "sim"
    assert x["raca"]["RACA_7"]["tamanho"] == t.SEM and x["raca"]["RACA_7"]["sem_fonte"] == 4  # sem ficha: nunca palpite


def test_coluna_que_nao_existe_para(tmp_path, monkeypatch):
    monkeypatch.setattr(t, "GUARDA", tmp_path)
    (tmp_path / "bear.html").write_text(PAG, encoding="utf-8")
    try:
        t.tamanho("bear:Polar")
    except LookupError as e:
        assert "Polar" in str(e)
    else:
        raise AssertionError("coluna inexistente passou")
