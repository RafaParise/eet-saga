import copy
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_convite as p  # noqa: E402

LOG = "".join(f"UVREF responde ~{x}~\n" for x in p.RESPOSTAS.values())


def certo():
    todos = ("Player1", "UVT0", "UVT1", "UVT2", "UVT3", "UVT4")

    def parada(area, ea, **g):
        return {"equipe": {q: {"area": area} for q in todos}, "fora": {"NEERA": {"area": area, "ea": ea, "itens": ["STAF01"]}} if ea else {}, "globais": g}
    s = {"antes": parada("BG2600", 0), "convidada": parada("BG3300", 3, uvconvneera=1), "enredo": parada("BG3300", 3, uvconvneera=1, neera_plot=2),
         "fim": parada("OH2010", 3, uvconvneera=1, meklinspawn=1), "dispensada": parada("OH2010", 128, uvconvneera=0), "entrou": parada("OH2010", 0)}
    s["entrou"]["equipe"]["NEERA"] = s["entrou"]["equipe"].pop("UVT0")
    return s


def test_certo_e_defeitos():
    assert p.comparar(certo(), LOG) == []
    assert p.comparar(certo(), LOG.replace("Ahem", ""))
    for estraga in (lambda s: s["antes"]["equipe"].pop("UVT4"), lambda s: s["convidada"]["fora"].clear(), lambda s: s["convidada"]["fora"]["NEERA"].update(itens=["MINHP1"]),
                    lambda s: s["enredo"]["globais"].update(neera_plot=1), lambda s: s["fim"]["fora"]["NEERA"].update(ea=128), lambda s: s["fim"]["globais"].pop("meklinspawn"),
                    lambda s: s["dispensada"]["globais"].update(uvconvneera=1), lambda s: s["entrou"]["equipe"].pop("NEERA")):
        s = copy.deepcopy(certo())
        estraga(s)
        assert p.comparar(s, LOG), "defeito passou"


def test_uma_parada_por_save():
    ps = p.passos()
    assert [x.split(":")[1].split(",")[0] for x in ps if x.startswith("saves:")] == list(p.PARADAS)
    assert max(int(m) for m in re.findall(r"fase\.(\d+)", " ".join(ps))) == len(p.fases())
