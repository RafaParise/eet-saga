"""As provas que o univo-core escreveu e o nucleo leu (ferramentas/propostas/t_MODULO_FUNCAO.py): cada uma roda contra a funcao de hoje, que ela chama de `funcao`"""
import importlib
import sys
import types
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))


def alvo(nome):
    """t_a_b_c -> (modulo, funcao): o maior modulo que existe e tem o resto como funcao"""
    p = nome[2:].split("_")
    for i in range(len(p) - 1, 0, -1):
        m, f = "_".join(p[:i]), "_".join(p[i:])
        if (AQUI / f"{m}.py").is_file() and hasattr(mod := importlib.import_module(m), f):
            return mod, f
    return None, None


@pytest.fixture(autouse=True)
def modulos_de_cada_uma():
    """o armas_de_longe daqui e o de entregas-eet tem o mesmo nome: quem entrava primeiro ficava, e a prova seguinte achava o errado (31/12)"""
    fora = Path.home() / "Projetos/univo-core/entregas-eet"
    dois = {x.stem for x in AQUI.glob("*.py")} & {x.stem for x in fora.glob("*.py")}
    guardados = {n: sys.modules.pop(n) for n in dois if n in sys.modules}  # o que outro teste da suite ja trouxe, daqui ou de la: sozinha a prova passava, na suite nao (02/01/2027)
    antes, caminho = set(sys.modules), sys.path[:]
    sys.path[:] = [str(AQUI), *(x for x in caminho if x != str(AQUI))]
    yield
    sys.path[:] = caminho
    for n in set(sys.modules) - antes:
        if str(getattr(sys.modules[n], "__file__", None) or "").startswith((str(AQUI), str(Path.home() / "Projetos/univo-core"), str((Path.home() / "Projetos/univo-core").resolve()))):
            del sys.modules[n]
    sys.modules.update(guardados)


@pytest.mark.parametrize("arq", sorted((AQUI / "propostas").glob("t_*.py")), ids=lambda x: x.stem)
def test_proposta(arq, monkeypatch):
    mod, _ = alvo(arq.stem)
    assert mod, f"{arq.stem}: o modulo ou a funcao mudou de nome"
    falso = types.ModuleType("funcao")
    falso.__dict__.update({k: v for k, v in vars(mod).items() if not k.startswith("__")})
    monkeypatch.setitem(sys.modules, "funcao", falso)
    exec(compile(arq.read_text(encoding="utf-8"), str(arq), "exec"), {"__name__": "__main__", "__file__": str(arq)})
