"""P300: todo item uvr* de arremesso, bala, flecha e seta que a EET criou tem cor propria no ar, e a cor e a do elemento dele"""
import re
import struct
from pathlib import Path

import arremesso_na_cor as a
import flecha_na_cor as f
import pytest

JOGO = Path.home() / "Jogos/_prova-1980"  # copia da EET com o componente 2000, sem o pacote da municao; so leitura
pytestmark = pytest.mark.skipif(not (JOGO / "override/uvrb2g.itm").exists(), reason="precisa da copia com o componente 2000")


@pytest.fixture(scope="module")
def j():
    return f.cb.Jogo(JOGO, f.EET)


@pytest.fixture(scope="module")
def por_tipo(j):
    out = {}
    for n in j.nomes(f.cb.ITM):
        if n.startswith("UVR"):
            out.setdefault(struct.unpack_from("<H", j.pega(n, f.cb.ITM), 0x1C)[0], set()).add(n)
    return out


def elemento(n):
    m = re.fullmatch(r"UVR.\d([FGAE])", n)
    return f.ELEMENTO[m[1]] if m else None


def test_arremesso(j, por_tipo):
    sim, fora = a.armas(j)
    todos = set().union(*(por_tipo[t] for t in (16, 21, 24, 25, 29)))
    assert len(todos) >= 63 and todos <= set(sim) and not todos & set(fora)
    for n in todos:
        assert elemento(n) in (None, sim[n][3][0][1]), n


def test_bala(por_tipo):
    tph = Path(__file__).with_name("bala_na_cor.tph").read_text(encoding="utf-8")
    cor = {n.upper(): int(c) for n, c in re.findall(r"~(\w+)~ => (\d+)", tph)}
    assert len(por_tipo[14]) >= 7
    for n in por_tipo[14]:
        assert cor.get(n) == elemento(n), n


def test_flecha_e_seta(j, por_tipo):
    for tipo in (f.FLECHA, f.VIROTE):
        c = f.cores(j, tipo)
        assert len(por_tipo[tipo]) >= 8
        for n in por_tipo[tipo]:
            assert c[n] and (not c[n][3] or c[n][2] == elemento(n)), n  # sem tiro novo = o tiro ja tem a cor do elemento (fogo, gelo, acido)
            assert c[n][3] or c[n][0] not in f.COMUNS, n
