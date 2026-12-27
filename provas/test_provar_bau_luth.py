import collections
import copy

import provar_bau_luth as b

C = collections.Counter
ITENS = C({("AROW02", 40, 0, 0, 1): 1, ("WAND02", 3, 0, 0, 1): 1, ("POTN08", 5, 0, 0, 1): 1, ("BAG02", 0, 0, 0, 1): 1, ("BAG03", 0, 0, 0, 1): 1, ("AMUL14", 0, 0, 0, 0): 1})
BOLSAS = {"BAG02.STO": C(MISC18=3), "BAG03.STO": C(AROW03=20)}


def certo():
    x = lambda h, g: {"heroi": h, "bau": g, "bolsas": copy.deepcopy(BOLSAS)}  # noqa: E731
    return {"antes": x(ITENS.copy(), C()), "guardou": x(C(), ITENS.copy()), "tirou": x(ITENS.copy(), C())}


def test_julgar():
    assert b.julgar(certo()) == [] and b.julgar({})[0].startswith("SEM PROVA")
    x = certo()
    x["guardou"]["heroi"][("BAG02", 0, 0, 0, 1)] = 1
    assert b.julgar(x) == ["nao entrou no bau: BAG02"]
    x = certo()
    del x["tirou"]["heroi"][("WAND02", 3, 0, 0, 1)]
    x["tirou"]["heroi"][("WAND02", 1, 0, 0, 1)] = 1
    assert "saiu diferente" in b.julgar(x)[0]
    x = certo()
    x["tirou"]["bolsas"]["BAG02.STO"] = None
    assert "a bolsa BAG02.STO" in b.julgar(x)[0]
