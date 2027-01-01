"""As provas que o univo-core escreveu e o nucleo leu (entregas-eet/propostas/t_MODULO_FUNCAO.py; o corredor e o mesmo da EET): cada uma roda contra a funcao de hoje, que ela chama de `funcao`"""
import importlib
import importlib.util
import sys
import types
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))


def daqui(m):
    """o modulo desta pasta: outra prova poe a pasta da EET na frente do caminho, e la ha modulo de mesmo nome com outro contrato (mapas_inteiros, 31/12)"""
    if AQUI == Path(getattr(mod := importlib.import_module(m), "__file__", None) or "/").resolve().parent:
        return mod
    ficha = importlib.util.spec_from_file_location(f"daqui_{m}", AQUI / f"{m}.py")
    ficha.loader.exec_module(mod := importlib.util.module_from_spec(ficha))
    return mod


def alvo(nome):
    """t_a_b_c -> (modulo, funcao): o maior modulo que existe e tem o resto como funcao"""
    p = nome[2:].split("_")
    for i in range(len(p) - 1, 0, -1):
        m, f = "_".join(p[:i]), "_".join(p[i:])
        if (AQUI / f"{m}.py").is_file() and hasattr(mod := daqui(m), f):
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


def test_modulo_de_mesmo_nome_em_outra_pasta_nao_engana(tmp_path, monkeypatch):
    (tmp_path / "mapas_inteiros.py").write_text("def pedidos(w): return 'outra'")
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "mapas_inteiros", raising=False)
    assert alvo("t_mapas_inteiros_pedidos")[0].pedidos(bytes(20)) == []
    sys.modules.pop("mapas_inteiros", None)
