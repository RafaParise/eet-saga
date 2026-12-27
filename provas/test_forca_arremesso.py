"""forca_arremesso.tph: arma arremessada a mao leva a Forca no acerto e no dano; o resto do item, e as armas com lancador, ficam iguais"""
import struct
import sys
from pathlib import Path

import pytest
import roteiro_consertado as rc

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from chave_jogo import K  # noqa: E402

JOGO = Path.home() / "Jogos/_prova-iwd2ui"  # so leitura: o rascunho e outra pasta
TPH = Path(__file__).with_name("forca_arremesso.tph")
MUDAM, FICAM = ("dagg05", "ax1h04", "bddart01", "aegis"), ("slng07", "bow15", "xbow15", "arow01")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


@pytest.fixture(scope="module")
def tres():
    ov = {x.name.lower(): x for x in (JOGO / "override").iterdir()}
    nomes = [f"{n}.itm" for n in (*MUDAM, *FICAM) if f"{n}.itm" in ov]
    assert len(nomes) >= 7, nomes
    return [{n: ov[n].read_bytes() for n in nomes}, *({n: b[0] for n, b in rc.consertar(JOGO, TPH, ("bd0103",), vezes=v, outros=nomes).items() if n.endswith(".itm")} for v in (1, 2))]


def alcance(s):
    o, n = struct.unpack_from("<I", s, 0x64)[0], struct.unpack_from("<H", s, 0x68)[0]
    return [o + 0x38 * i for i in range(n) if s[o + 0x38 * i] == 2]


def test_arremesso_leva_forca_nos_dois_e_so_isso_muda(tres):
    a, z, _ = tres
    vistos = 0
    for n in (f"{x}.itm" for x in MUDAM):
        if n not in a:
            continue
        vistos += 1
        c = bytearray(a[n])
        for h in alcance(c):
            f, = struct.unpack_from("<I", z[n], h + 0x26)
            assert f & 1 and not f & 0xC, n
            c[h + 0x26:h + 0x2A] = z[n][h + 0x26:h + 0x2A]
        assert bytes(c) == z[n] != a[n], n
    assert vistos >= 3


def test_funda_arco_besta_e_flecha_iguais(tres):
    assert all(tres[0][f"{n}.itm"] == tres[1][f"{n}.itm"] for n in FICAM if f"{n}.itm" in tres[0])


def test_duas_vezes_da_no_mesmo(tres):
    assert tres[1] == tres[2]
