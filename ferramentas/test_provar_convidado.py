import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_convidado as p  # noqa: E402


def certo():
    def parada(area, ea):
        eq = {q: {"area": area} for q in ("Player1", "UVT0", "UVT1", "UVT2", "UVT3", "UVT4")}
        return {"equipe": eq, "fora": {"NEERA": {"area": area, "ea": ea, "con": 11, "itens": ["STAF01"]}} if ea else {}}
    return {"antes": parada("BG2600", 0), "juntos": parada("BG2600", 3), "longe": parada("BG2300", 3), "recarregou": parada("BG2300", 3), "dispensada": parada("BG2300", 128)}


def test_certo_e_defeitos():
    assert p.comparar(certo()) == []
    for estraga in (lambda s: s["antes"]["equipe"].pop("UVT4"), lambda s: s["juntos"]["equipe"].update(NEERA={}), lambda s: s["longe"]["fora"].clear(),
                    lambda s: s["longe"]["fora"]["NEERA"].update(area="BG2600"), lambda s: s["recarregou"]["fora"]["NEERA"].update(ea=128),
                    lambda s: s["dispensada"]["fora"]["NEERA"].update(ea=3), lambda s: s["dispensada"]["fora"]["NEERA"].update(itens=[])):
        s = copy.deepcopy(certo())
        estraga(s)
        assert p.comparar(s), "defeito passou"


def test_roteiro_espera_fases_que_existem():
    n = len(p.fases())
    assert all(int(x.split("fase.")[1].split("[")[0]) <= n for x in p.passos() if "UVREF.fase." in x)
