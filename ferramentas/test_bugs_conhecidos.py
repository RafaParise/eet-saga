import json

import bugs_conhecidos as b


def test_julgar():
    j = lambda x, textos={}, tem=(), bat=(), c=0: b.julgar(x, textos, tem, bat, lambda _: c)  # noqa: E731
    assert j({"estado": "aberto"}) and j({"estado": "motivo"}) and not j({"estado": "motivo", "nota": "original"})
    r = {"estado": "conserto", "prova": {"bcs": "a", "tem": ["x+"]}}
    assert j(r) and j(r, {"a": "y"}) and not j(r, {"a": "xx"})
    assert j({"estado": "conserto", "prova": {"arquivo": "a.2da"}}) and not j({"estado": "conserto", "prova": {"arquivo": "a.2da"}}, tem={"a.2da"})
    assert j({"estado": "conserto", "prova": {"bateria": "boo"}}) and not j({"estado": "conserto", "prova": {"bateria": "boo"}}, bat={"boo"})
    assert j({"estado": "conserto", "prova": {"comando": "z.py"}}, c=1) and not j({"estado": "conserto", "prova": {"comando": "z.py"}})


def test_lista():
    l = json.loads(b.LISTA.read_text())
    assert len({x["id"] for x in l}) == len(l) and all(x["fonte"] and x["o_que"] and x["estado"] in ("aberto", "motivo", "conserto") for x in l)
