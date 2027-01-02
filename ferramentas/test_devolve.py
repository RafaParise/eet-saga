"""devolve.py, e a regra: nenhuma prova devolve arquivo sem a data"""
import ast
import os
from pathlib import Path

import pytest
from devolve import devolve, lembra

AQUI = Path(__file__).resolve().parent


def test_volta_o_conteudo_e_a_data(tmp_path):
    f, novo = tmp_path / "ui.menu", tmp_path / "novo.lua"
    f.write_bytes(b"menu")
    os.utime(f, ns=(10**18, 10**18))
    a, b = lembra(f), lembra(novo)
    f.write_bytes(a.decode().upper().encode())
    novo.write_bytes(b"x")
    devolve(f, a)
    devolve(novo, b)
    assert f.read_bytes() == b"menu" and f.stat().st_mtime_ns == 10**18 and b is None and not novo.exists()


def sem_data(fonte):
    """linhas de write_bytes ou write_text dentro de um finally"""
    return [n.lineno for t in ast.walk(ast.parse(fonte)) if isinstance(t, ast.Try) for x in t.finalbody for n in ast.walk(x)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("write_bytes", "write_text")]


def test_acusa_quem_devolve_sem_a_data():
    assert sem_data("try:\n    pass\nfinally:\n    m.write_bytes(o)\n") == [4] and sem_data("m.write_bytes(o)\ntry:\n    pass\nfinally:\n    devolve(m, o)\n") == []


@pytest.mark.parametrize("f", sorted([*AQUI.glob("provar_*.py"), *AQUI.glob("sondar_*.py")]), ids=lambda f: f.stem)
def test_prova_devolve_com_a_data(f):
    assert sem_data(f.read_text(encoding="utf-8")) == []
