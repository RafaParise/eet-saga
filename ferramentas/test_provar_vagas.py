"""o plano e o juiz da provar_vagas.py, com um jogo de brinquedo"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_vagas as t  # noqa: E402


def test_abre_na_ordem_e_o_ultimo_e_o_da_escolha():
    pl = {"A": (1, ["x", "y", "z"], [(["x", "y", "z"], "p1"), (["x"], "p2")]), "B": (1, ["x"], [(["x"], "p3")])}
    lua = [x for _, x in t.fases(pl)]
    abre = [re.findall(r'"UVT(\d)",ApplySpellRES\("(\w+)"', x, re.I) for x in lua]
    assert [x for x in abre if x] == [[("0", "x")], [("0", "y")], [("0", "z"), ("1", "x")], [("0", "p1"), ("1", "p3")], [("0", "x")], [("0", "p2")]]
    assert sum("SaveGame" in x for x in lua) == 2


def test_juiz(monkeypatch):
    monkeypatch.setattr(t, "deixa", lambda l, n: {(206, 0, 0, n)})
    pl = {"A": (1, ["x", "y"], [(["y", "x"], "p1"), (["y"], "p2")]), "OLHA": (1, ["x", "y"], [])}
    f = lambda *n: {(206, 0, 0, x) for x in n}  # noqa: E731
    olha = ({"x", "y"}, set())
    certo = [{"A": ({"y"}, f("p1")), "OLHA": olha}, {"A": (set(), f("p1", "p2")), "OLHA": olha}]
    assert t.julgar(None, pl, certo) == []
    for k, quem, valor in ((0, "A", (set(), f("p1"))), (0, "A", ({"x"}, f("p1"))), (0, "A", ({"x", "y"}, f("p1"))), (0, "A", ({"y"}, set())), (1, "OLHA", ({"x"}, set()))):
        ruim = [dict(e) for e in certo]
        ruim[k][quem] = valor
        assert t.julgar(None, pl, ruim), (k, quem, valor)


def test_juiz_dos_botoes():
    assert t.julgar_clique({"x", "y"}, {"y"}) == []
    assert all(t.julgar_clique({"x", "y"}, s) for s in ({"x", "y"}, set(), {"z"}))
