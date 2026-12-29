import provar_item_preso as f


def certo():
    e, p = "SHLD05", f.PEDRA
    dois = {21: f.ANTIGO}
    return {"comprou": ({21: e, 22: p}, dois, set()), "vestiu": ({2: e, 22: p}, dois, set()), "tirou": ({21: e, 22: p}, dois, set()), "largou": ({}, dois, {e, p}), "controle": ({}, dois, {e, p})}


def test_certo():
    assert f.comparar(certo(), {"shld05"})[0] == 0


def test_defeitos():
    assert f.comparar(certo(), {"shld18"})[0] == 1
    for x, itens in (("vestiu", {21: "SHLD05"}), ("tirou", {2: "SHLD05"}), ("largou", {21: "SHLD05"})):
        r = certo()
        r[x] = (itens, *r[x][1:])
        assert f.comparar(r, set())[0] == 1, x
    r = certo()
    r["largou"] = ({}, r["largou"][1], set())
    assert f.comparar(r, set())[0] == 1  # sumiu em vez de ir ao chao


def test_controle_que_sai_nao_prova_nada():
    r = certo()
    r["controle"] = ({}, {}, set())
    assert f.comparar(r, set())[0] == 2
    assert f.comparar({}, set())[0] == 2
