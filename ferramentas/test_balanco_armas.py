import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import balanco_armas as b  # noqa: E402


def arma(p, dano, nome):
    return {"pericia": p, "enc": 1, "larga": True, "nome": nome, "golpes": [{"dano": dano}]}


def test_piso():
    ps = [p for p in b.PERICIAS if p not in b.MIRA]
    armas = {f"a{p}_{i}": arma(p, 3 if p == 101 else 8, f"n{p}{i}") for p in ps for i in range(5)}
    armas |= {f"forte{i}": arma(101, 9, f"maca {i}") for i in range(4)} | {"copia": arma(101, 9, "maca 0")}
    m = {"armas": armas, "alcance": {j: [] for j in b.JOGOS} | {"BG1": [n for n in armas if n[0] == "a"]}}
    [(jogo, corte, notas)] = b.piso(m)
    assert jogo == "BG1" and corte == 6.4 and [n for n, (x, _) in notas.items() if x < corte] == ["maca"]
    dep = b.piso(m, {"BG1": ["forte0", "forte1", "forte2", "forte3"]})[0][2]["maca"]
    assert dep == (7.8, 9)
    assert b.piso(m, {"BG1": ["forte0", "copia"]})[0][2]["maca"][1] == 6  # mesmo nome conta uma vez
