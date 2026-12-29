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
    certo = [("uvmal1", j + 1, 0) for j in CERTO]
    assert m.comparar(certo, d)[1:] == ([], [])
    assert m.comparar(certo[:3], d)[2]  # poucos golpes nao provam
    assert m.comparar([*certo, ("uvmal1", 10, 0)], d)[1]  # fora do dado
    assert m.comparar([("uvmal1", 3 + i % 4, 0) for i in range(20)], d)[1]  # 1d4+2 cabe no 2d4+1, mas a media acusa
    assert m.comparar([("uvmal1", j, 0) for j in CERTO], d)[1]  # sem o encanto
    assert m.comparar([(a, j, 2) for a, j, _ in certo], d, {"uvmal1": 2})[1] == [] and m.comparar(certo, d, {"uvmal1": 2})[1]  # o dado contra grandes


def test_ate_quebrar():
    log = "\n".join(["UVREF ETAPA g0", "INFO: UVREF REG a //^0xffbed7d7Ana^-: Roll:5 // Bia: Roll:3 // ^0xffbed7d7Ana^-: Arma Quebrada^- // Ana: Roll:9",
                     "UVREF REG Ana: Roll:10 // Bia: Roll:4", "UVREF ETAPA g1", "UVREF REG Ana: Roll:2"])
    r = m.ate_quebrar(log)
    assert "Roll:5" in r and "Roll:3" in r and "Roll:4" in r and "Roll:2" in r
    assert "Roll:9" not in r and "Roll:10" not in r


def test_roteiro():
    sys.path.insert(1, str(Path.home() / "Projetos/univo-core/entregas-eet"))
    mc = pytest.importorskip("medir_regras_combate")
    gs = m.grupos([f"arma{i}" for i in range(8)])
    assert [len(g) for g in gs] == [6, 2]
    lua, passos = m.roteiro(mc, gs, 1000)
    assert lua.count("ETAPA g") == 2 and all(f"arma{i}" in lua for i in range(8)) and "foto:g1" in passos


def test_firme_so_muda_a_marca():
    import provar_dado_arma  # noqa: PLC0415
    b = bytes(range(0x72))
    f = provar_dado_arma.firme(b)
    assert f[0x18] == b[0x18] | 0x40 and f[:0x18] + f[0x19:] == b[:0x18] + b[0x19:]
