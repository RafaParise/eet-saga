import consertos_perdidos as c


def test_so_conta_o_que_ficou_velho_no_bif():
    dado = {"yago.bcs": b"novo", "igual.bcs": b"x", "levado.bcs": b"novo", "sobg1.bcs": b"novo", "foto.png": b"novo"}
    bif = {("yago", "bcs"): b"velho", ("igual", "bcs"): b"x", ("levado", "bcs"): b"velho", ("foto", "png"): b"velho"}
    r = c.perdidos({n: (lambda d=d: d) for n, d in dado.items()}, {"levado.bcs"}, lambda n, e: bif[n, e], lambda n, e: (n, e) in bif)
    assert r == [("bcs", "yago")]


def test_voltaram_separa_sumido_de_igual_ao_original(tmp_path):
    for n, d in {"certo.itm": b"novo", "velho.itm": b"velho"}.items():
        (tmp_path / n).write_bytes(d)
    over = {p.name: p for p in tmp_path.iterdir()}
    r = c.voltaram(["certo.itm", "velho.itm", "sumiu.cre", "nota.txt"], over, lambda n, e: b"velho", lambda n, e: True)
    assert r == (3, ["sumiu.cre"], ["velho.itm"])
