import re

import provar_desarme_jogos as j

BOM = ["nada - 1 2", "acerta Table 1 34 10", "fim Table 1 1 34", "nada Container 2 3 4", "resistiu Container 2 3 8", "desfez Container 2 15 8"]


def test_quatro_provas_por_area_e_cada_falta_aparece():
    assert j.comparar("ar0317", {"Table 1": 0, "Container 2": 0}, BOM) == []
    assert len(j.comparar("ar0317", {"Table 1": 1, "Container 2": 1}, BOM)) == 2
    assert len(j.comparar("ar0317", {"Table 1": 1, "Container 2": 1}, [])) == 4
    assert j.comparar("ar0317", {}, BOM)[0].startswith("SEM PROVA")


def test_passos_seguem_as_fases():
    c = (10, 10, 20, 20)
    n = len(j.fases("ar0317", c, c)) * len(j.AREAS)
    f = [int(x) for x in re.findall(r"fase\.(\d+)", " ".join(j.passos(list(j.AREAS))))]
    assert f == sorted(f) and f[-1] == n + 1 and len([x for x in j.passos(list(j.AREAS)) if x.startswith("saves:")]) == len(j.AREAS)
