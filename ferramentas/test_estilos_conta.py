"""test_estilos_conta.py - a conta dos estilos: chance, critico e o empate que conta como dominado"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilos_conta as e  # noqa: E402


def test_chance():
    assert e.chance(20, 10) == 11 / 20 and e.chance(20, -10) == 1 / 20 and e.chance(0, 10) == 19 / 20
    assert e.chance(20, -10) == 1 / 20 and e.chance(0, 10) == 19 / 20
    assert e.golpe(20, 10, 10, 0) == pytest.approx(6) and e.golpe(20, 10, 10, 1) == pytest.approx(6.5)


def test_dominado():
    um, duas, esc = "arma unica (longa)", "duas armas (longa e curta)", "escudo (longa)"
    assert e.dominados({um: (5, 3), duas: (6, 3), esc: (4, 2)}) == [(um, duas)]
    assert not e.dominados({um: (5, 3), duas: (6, 4), esc: (4, 2)})


def test_ponto_nunca_piora():
    for n in e.NIVEIS:
        for m in e.MAOS:
            v = [e.conta(n, m, p) for p in (0, 1, 2)]
            assert all(b[0] >= a[0] and b[1] <= a[1] for a, b in zip(v, v[1:])), (n, m, v)
