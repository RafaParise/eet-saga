import provar_cenas_presas as c
import provar_perseguicao as p


def test_conta_quem_chegou_perto():
    antes = ((0, 0), {1: (500, 0), 2: (0, 500), 3: (300, 0)})
    assert p.vieram(antes, ((0, 0), {1: (100, 0), 2: (0, 480), 3: (300, 0), 9: (1, 1)})) == (1, 3)


def test_julga():
    certo = {"invisivel-velho": (9, 12), "invisivel-novo": (0, 12), "visivel-novo": (8, 12)}
    assert all(ok for ok, _ in p.julgar(certo))
    assert [ok for ok, _ in p.julgar({**certo, "invisivel-novo": (4, 12)})] == [True, False, True]
    assert next(p.julgar({}))[0] is None


def test_cenas():
    z = {("ettin", "velho"): ["chegou"], ("ettin", "novo"): ["chegou", "fim"], ("vivo", "velho"): ["chegou", "fim"], ("neera", "novo"): []}
    assert [ok for ok, _ in c.julgar(z)] == [True, True, True, None]
    assert [ok for ok, _ in c.julgar({("ettin", "velho"): ["chegou", "fim"], ("neera", "novo"): ["chegou"]})] == [False, False]
