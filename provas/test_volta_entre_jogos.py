"""volta_entre_jogos.py: livre nao se confunde com cena, e juizo que o jogo desmente reprova"""
import volta_entre_jogos as v


def mundo(**k):
    base = {"areas": {"ar0020", "bg4800", "id2000", "id1000", "iw1000", "iw6000", "oh8000", "bg2600"}, "comeco": set(), "porta": set(), "mapa": {("ar0020", "bg4800"), ("bg4800", "ar0020")},
            "cena": {("ar0020", "id2000"): {"x.bcs"}, ("id2000", "ar0020"): {"y.bcs"}, ("iw1000", "iw6000"): {"voo.bcs"}, ("*", "oh8000"): {"geral.bcs"}}}
    return base | k


def test_medir():
    area, par = v.medir(mundo())
    assert area["bg4800"] == "livre" and area["iw6000"] == "cena" and area["bg2600"] in ("nunca", "solta") and area["id1000"] in ("nunca", "solta")
    assert par["saga", "IWD1"] == "cena" == par["IWD1", "saga"] and par["IWD1", "IWD2"] == "nunca" == par["saga", "BP"]


def test_a_cena_de_dono_desconhecido_nao_abre_caminho():
    assert v.medir(mundo())[1]["saga", "BP"] == "nunca"


def test_conferir():
    _a, par = v.medir(mundo())
    j = {f"{x}|{y}": {"volta": "nao"} for x, y in par}
    assert v.conferir(par, j) == []
    assert any("nao tem caminho nenhum" in z for z in v.conferir(par, j | {"saga|BP": {"volta": "sim"}}))
    assert any("sem juizo: saga|BP" in z for z in v.conferir(par, {k: x for k, x in j.items() if k != "saga|BP"})) and any("sobrou: a|b" in z for z in v.conferir(par, j | {"a|b": {}}))
