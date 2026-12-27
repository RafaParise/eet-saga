import copy

import provar_neera_sai as m

LOG = "UVREF lista convidada 1 NEERAM=4\nUVREF lista tela 0 \nUVREF lista volta 1 NEERAM=4\nUVREF lista morta 1 NEERAM=0\n"


def boa():
    dentro = lambda: ({"ea": 3, "fala": "NEERAJ"}, {"uvconvneera": 1, "neeraparty": 1})  # noqa: E731
    return {"convidada": dentro(), "tela": ({"ea": 128, "fala": "NEERAP_"}, {}), "volta": dentro(), "morta": dentro()}


def test_comparar():
    assert m.comparar(boa(), LOG) == []
    for muda, diz in ((lambda x: x["tela"][1].update(neeraparty=1), "NEERAPARTY = 1"), (lambda x: x["tela"][0].update(fala="NEERAJ"), "conversa NEERAJ"), (lambda x: x["volta"][0].update(ea=128), "alianca 128")):
        s = copy.deepcopy(boa())
        muda(s)
        assert any(diz in z for z in m.comparar(s, LOG)), diz
    assert "morta" in m.comparar(boa(), LOG.replace("morta 1 NEERAM=0", "morta 0 "))[0]


def test_conta_as_falas_e_passa_pela_despedida():
    x = m.lua()
    assert x.count("uvFalas = (uvFalas or 0) + 1") == 1 and x.index("sem andar") < x.index("andando") < x.index("lista tela")


def test_cada_parada_tem_o_seu_save():
    assert sum("SaveGame" in x for *_, x in m.fases()) == len(m.PARADAS) and sum(x.startswith("saves:") for x in m.passos()) == 5
