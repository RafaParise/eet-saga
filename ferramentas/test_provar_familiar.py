import copy
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402


def certo():
    def eq(area, mais=0, menos=0, itens=()):
        return {"Player1": {"area": area, "vida": 12, "con": 16, "itens": []}, "UVT0": {"area": area, "vida": 50 + mais, "con": 15, "itens": list(itens)},
                "UVT1": {"area": area, "vida": 60 + mais - menos, "con": 14 - (menos > 0), "itens": []}}
    fam = lambda area, *n: {q: {"area": area, "ea": 3} for q in n}
    g = {"uvfoc1": 1, "uvfoc2": 1, "k#famsum": 1}
    return {"antes": {"equipe": eq("BG2600"), "fora": {}, "globais": {}},
            "tres": {"equipe": eq("BG2600", 6), "fora": fam("BG2600", "famrab", "uvfam1", "uvfam2"), "globais": g},
            "longe": {"equipe": eq("BG2300", 6), "fora": fam("BG2300", "famrab", "uvfam1", "uvfam2"), "globais": g},
            "mochila": {"equipe": eq("BG2300", 6, 0, ["UVF041"]), "fora": fam("", "uvfam1"), "globais": g},
            "solto": {"equipe": eq("BG2300", 6), "fora": fam("BG2300", "uvfam1"), "globais": g},
            "morreu": {"equipe": eq("BG2300", 6, 6), "fora": fam("BG2300", "uvfam1"), "globais": {**g, "uvfoc2": 0}}}


def test_comparar():
    assert p.comparar(certo()) == []
    s = copy.deepcopy(certo())
    s["longe"]["fora"]["uvfam2"]["area"] = "BG2600"
    s["morreu"]["equipe"]["Player1"]["con"] = 15
    assert len(p.comparar(s)) == 2


def test_roteiro_bate_com_as_fases():
    ps = p.passos()
    assert max(int(m) for m in re.findall(r"fase\.(\d+)", " ".join(ps))) == len(p.fases()) - 1
    assert [x.split(":")[1].split(",")[0] for x in ps if x.startswith("saves:")] == list(p.PARADAS)
