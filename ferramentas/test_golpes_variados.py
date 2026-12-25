"""golpes_variados.py com item inventado: nada do jogo aqui"""
import re
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import golpes_variados as g  # noqa: E402


def item(golpes, tipo=20, flags=4, letras=b"S1", icone=b"IXX"):
    """golpes: [(ataque, (alto, revés, estocada))]"""
    b = bytearray(0x72)
    b[:8] = b"ITM V1  "
    struct.pack_into("<IH", b, 0x18, flags, tipo)
    b[0x22:0x24] = letras
    b[0x3A:0x3A + len(icone)] = icone
    struct.pack_into("<IH", b, 0x64, 0x72, len(golpes))
    for a, p in golpes:
        h = bytearray(b"\x07" * 56)
        h[0] = a
        struct.pack_into("<3H", h, 0x2C, *p)
        b += h
    return bytes(b)


TODOS = [(a, b, 100 - a - b) for a in range(101) for b in range(101 - a)]


@pytest.mark.parametrize("de, para", [((50, 50, 0), (40, 40, 20)), ((60, 40, 0), (48, 32, 20)), ((0, 20, 80), (22, 18, 60)), ((10, 10, 80), (20, 20, 60)),
                                      ((20, 10, 70), (25, 15, 60)), ((34, 33, 33), (34, 33, 33)), ((0, 95, 5), (28, 60, 12)), ((0, 0, 100), (20, 20, 60))])
def test_exemplos(de, para):
    assert g.variado(de) == para


def test_todo_peso_possivel_fica_com_tres_golpes_e_soma_100():
    for p in TODOS:
        q = g.variado(p)
        assert sum(q) == 100 and min(q) >= g.PISO and max(q) <= g.TETO, (p, q)


def test_rodar_de_novo_nao_muda():
    assert all(g.variado(g.variado(p)) == g.variado(p) for p in TODOS)


@pytest.mark.parametrize("p", [(0, 0, 0), (100, 100, 100)])
def test_soma_diferente_de_100_nao_e_mexida(p):
    assert g.variado(p) == p


def test_so_os_seis_bytes_do_ataque_de_mao_mudam():
    b = item([(1, (50, 50, 0)), (2, (50, 50, 0)), (1, (0, 20, 80))])
    r = g.remendado(b)
    mudou = {i for i, (x, y) in enumerate(zip(b, r)) if x != y}
    assert len(r) == len(b) and mudou
    assert mudou <= {0x72 + 56 * i + 0x2C + k for i in (0, 2) for k in range(6)}


@pytest.mark.parametrize("fora", [{"tipo": 15}, {"tipo": 24}, {"tipo": 28}, {"flags": 0}, {"letras": b"\0\0"}, {"letras": b"  "}, {"icone": b""}])
def test_o_que_nao_e_arma_de_mao_fica_igual(fora):
    b = item([(1, (50, 50, 0))], **fora)
    assert g.ataques(b) == [] and g.remendado(b) == b


def test_medir_pede_o_desenho_do_golpe_que_falta():
    tab, pede = g.medir({"A": item([(1, (50, 50, 0))]), "B": item([(1, (0, 35, 65))], tipo=30, flags=6, letras=b"HB")})
    assert pede == {("S1", "A5"), ("HB", "A2")}
    assert tab["espada"][50, 50, 0] == 1 and tab["alabarda, duas mãos"][0, 35, 65] == 1


def test_o_remendo_usa_os_mesmos_numeros_e_tipos():
    t = (Path(g.__file__).parents[1] / "mods/univo_eet/lib/golpes_variados.tph").read_text(encoding="utf-8")
    for nome, v in (("novo", g.NOVO), ("teto", g.TETO), ("piso", g.PISO)):
        assert f"OUTER_SET univo_{nome} = {v}\n" in t
    tipos = {int(x) for x in re.findall(r"univo_tipo = (\d+)", t)} | set(range(*(int(x) + i for i, x in enumerate(re.search(r"univo_tipo >= (\d+) && univo_tipo <= (\d+)", t).groups()))))
    assert tipos == set(g.MAO)


def test_jogo_ilegivel_sai_com_2(tmp_path):
    assert g.main([str(tmp_path), "--provar"]) == 2
    assert list(tmp_path.iterdir()) == []
