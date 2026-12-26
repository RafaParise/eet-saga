import provar_cenas_presas as c
import provar_perseguicao as p


def test_conta_quem_saiu_do_lugar():
    antes = ((0, 0), [(500, 0), (0, 500), (300, 0)])
    assert p.vieram(antes, ((0, 0), [(0, 480), (300, 0), (100, 0)])) == (1, 3)
    assert p.vieram(antes, ((0, 0), [(300, 0), (500, 0), (0, 500)])) == (0, 3)


def test_julga():
    certo = {"invisivel-velho": (9, 12), "invisivel-novo": (0, 12), "visivel-novo": (8, 12)}
    assert all(ok for ok, _ in p.julgar(certo))
    assert [ok for ok, _ in p.julgar({**certo, "invisivel-novo": (4, 12)})] == [True, False, True]
    assert next(p.julgar({}))[0] is None


def test_cenas():
    z = {("ettin", "velho"): ["chegou"], ("ettin", "novo"): ["chegou", "fim"], ("vivo", "velho"): ["chegou", "fim"], ("vivo", "novo"): []}
    assert [ok for ok, _ in c.julgar(z, {})] == [True, True, True, None]
    assert [ok for ok, _ in c.julgar({("ettin", "velho"): ["chegou", "fim"], ("ettin", "novo"): ["chegou"]}, {})] == [False, False]
    n = {("neera", "velho"): [], ("neera", "novo"): [], ("ponte", "velho"): [], ("ponte", "novo"): []}
    assert [ok for ok, _ in c.julgar(n, {k: k != ("neera", "velho") for k in n})] == [True] * 4
    assert [ok for ok, _ in c.julgar(n, {k: False for k in n})] == [True, False, False, False]
