import copy

import provar_easthaven_pelo_mapa as e


def test_julgar_e_roteiro():
    boa = {n: {"area": a, "equipe": 5, "cinco": dict.fromkeys("abcde", a)} for n, a in e.PARADAS}
    assert e.julgar(boa) == [] and e.julgar({})[0].startswith("SEM PROVA")
    for muda, diz in ((lambda x: x["easthaven"].update(area="ID2100"), "esperava ID1000"), (lambda x: x["taverna"]["cinco"].update(a="ID1000"), "para tras"), (lambda x: x["kuldahar"].update(equipe=4), "4 na equipe")):
        y = copy.deepcopy(boa)
        muda(y)
        assert any(diz in z for z in e.julgar(y)), diz
    assert 'ActionOverride("HJOLLDER",DestroySelf())' in e.lua() and "clique:WORLD_MAP/TRAVEL_BUTTON" in e.passos() and "clique:WORLD_MAP/TRAVEL_BUTTON" not in e.passos(True)
