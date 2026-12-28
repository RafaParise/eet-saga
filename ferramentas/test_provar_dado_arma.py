import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_dado_arma as m  # noqa: E402

CERTO = [2, 5, 5, 8, 4, 6, 5, 5, 3, 7]  # 2d4, media 5


def test_dado():
    b = bytearray(0x72 + 56)
    struct.pack_into("<I", b, 0x64, 0x72)
    b[0x72 + 0x16], b[0x72 + 0x18] = 4, 2
    struct.pack_into("<h", b, 0x72 + 0x1A, 3)
    assert m.dado(b) == (2, 4, 3)


def test_comparar():
    d = {"uvmal1": (2, 4, 1)}
    certo = [("uvmal1", j, 1) for j in CERTO]
    assert m.comparar(certo, d)[1:] == ([], [])
    assert m.comparar(certo[:3], d)[2]  # poucos golpes nao provam
    assert m.comparar([*certo, ("uvmal1", 9, 1)], d)[1]  # fora do dado
    assert m.comparar([("uvmal1", 2 + i % 4, 1) for i in range(20)], d)[1]  # 1d4+1 cabe no 2d4, mas a media acusa
    assert m.comparar([("uvmal1", j, 0) for j in CERTO], d)[1]  # sem o encanto


def test_roteiro():
    sys.path.insert(1, str(Path.home() / "Projetos/univo-core/entregas-eet"))
    mc = pytest.importorskip("medir_regras_combate")
    gs = m.grupos([f"arma{i}" for i in range(8)])
    assert [len(g) for g in gs] == [6, 2]
    lua, passos = m.roteiro(mc, gs, 1000)
    assert lua.count("ETAPA g") == 2 and all(f"arma{i}" in lua for i in range(8)) and "foto:g1" in passos
