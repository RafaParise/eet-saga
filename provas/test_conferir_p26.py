import conferir_p26 as c

LISTA = {n for p in c.PARES for n in p} | {"spwi402"}
TEM = {1: {n for n in LISTA if n.startswith("spwi")}, 2: {n for n in LISTA if n.startswith("sppr")}}


def test_sao_os_21_pares_do_pedido():
    assert len(c.PARES) == len(set(c.PARES)) == 21


def test_tudo_certo_nao_acusa():
    assert c.julgar(c.PARES, TEM, set(), lambda n: ["loja"]) == []


def test_acusa_cada_falta():
    assert c.julgar(c.PARES, TEM, {"spwi402"}, lambda n: ["loja"]) == ["spwi402 ainda está na HIDESPL.2DA"]
    assert c.julgar(c.PARES, TEM, set(), lambda n: []) == ["nenhuma loja vende o pergaminho da spwi402"]
    a, b = c.PARES[0]
    assert any(b in x for x in c.julgar(c.PARES, TEM, {b}, lambda n: ["loja"]))
    sem = {1: TEM[1] - {"spwi402"}, 2: TEM[2]}
    assert "spwi402 não está na lista do mago" in c.julgar(c.PARES, sem, set(), lambda n: ["loja"])
