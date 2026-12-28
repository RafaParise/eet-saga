"""guarda_data: devolve conteudo e data; e os programas da versao final usam o par, sem devolver so os bytes"""
import importlib
import os
import re
from pathlib import Path

import guarda_data as md
import pytest

AQUI = Path(__file__).resolve().parent
USAM = ("provar_bau_luth", "provar_convidado_luta", "provar_emboscadas", "provar_escolha", "provar_janela_talentos", "provar_morte_convidado", "provar_morte_luth", "provar_saidas", "provar_trono")


def test_devolve_bytes_e_data(tmp_path):
    f = tmp_path / "ui.menu"
    f.write_bytes(b"velho")
    os.utime(f, ns=(1_700_000_000_123_456_789,) * 2)
    data = f.stat().st_mtime_ns
    b = md.le(f)
    f.write_bytes(b"da prova")
    assert f.stat().st_mtime_ns != data
    md.devolve(f, b)
    assert (f.read_bytes(), f.stat().st_mtime_ns) == (b"velho", data)


def test_recusa_o_que_nao_foi_lido(tmp_path):
    f = tmp_path / "a.bcs"
    f.write_bytes(b"x")
    with pytest.raises(KeyError):
        md.devolve(f, b"x")
    md.le(f)
    with pytest.raises(ValueError):
        md.devolve(f, b"outro")
    assert f.read_bytes() == b"x"


@pytest.mark.parametrize("nome", USAM)
def test_ninguem_devolve_so_os_bytes(nome):
    t = (AQUI / f"{nome}.py").read_text(encoding="utf-8")
    assert "md.le(" in t and "md.devolve(" in t
    assert not re.search(r"\.write_bytes\((original|velho|antes(\[\w+\])?)\)", t.replace("guarda.write_bytes(original)", ""))
    assert Path(importlib.import_module(nome).md.__file__).parent == AQUI  # a EET tem um mesma_data.py: nome igual carregaria o dela
