"""As provas que o univo-core escreveu e o nucleo leu (entregas-eet/propostas/t_MODULO_FUNCAO.py; o corredor e o mesmo da EET): cada uma roda contra a funcao de hoje, que ela chama de `funcao`"""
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


@pytest.mark.parametrize("arq", sorted((AQUI / "propostas").glob("t_*.py")), ids=lambda x: x.stem)
def test_proposta(arq, monkeypatch):
    mod, _ = alvo(arq.stem)
    assert mod, f"{arq.stem}: o modulo ou a funcao mudou de nome"
    falso = types.ModuleType("funcao")
    falso.__dict__.update({k: v for k, v in vars(mod).items() if not k.startswith("__")})
    monkeypatch.setitem(sys.modules, "funcao", falso)
    exec(compile(arq.read_text(encoding="utf-8"), str(arq), "exec"), {"__name__": "__main__", "__file__": str(arq)})
