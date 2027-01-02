"""de_fora.py: traz(nome) importa um modulo de univo-core/entregas-eet sem misturar os de mesmo nome (sao mais de 20: armas_de_longe, tinta_inicial...).

O Python guarda cada modulo pelo nome, e quem chega primeiro fica: com o armas_de_longe daqui ja trazido, o armas_de_mao de la quebrava, e so na suite inteira (02/01/2027).
O de fora ve os de la; depois, quem importar pelo nome recebe os desta pasta.
"""
import importlib
import sys
from pathlib import Path

AQUI, FORA = Path(__file__).resolve().parent, Path.home() / "Projetos/univo-core/entregas-eet"


def traz(nome, fora=FORA):
    dois = {n for n in list(sys.modules) if (AQUI / f"{n}.py").exists() and (fora / f"{n}.py").exists()} - {nome}
    meus, caminho = {n: sys.modules.pop(n) for n in dois}, sys.path[:]
    sys.path.insert(0, str(fora))
    try:
        return importlib.import_module(nome)
    finally:
        for n in [n for n, x in sys.modules.items() if n != nome and (AQUI / f"{n}.py").exists() and Path(getattr(x, "__file__", None) or AQUI / "x").resolve().parent != AQUI]:
            del sys.modules[n]
        sys.modules.update(meus)
        sys.path[:] = [str(AQUI), *(x for x in caminho if x not in (str(AQUI), str(fora))), str(fora)]
