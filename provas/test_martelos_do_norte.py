"""martelos_do_norte.tph (P298): cada martelo do Icewind Dale 2 aponta para um tiro com desenho de martelo, so esses 2 bytes mudam, e nenhum arremesso da saga fica sem desenho"""
import struct
import sys
from pathlib import Path

import pytest
import roteiro_consertado as rc

import flecha_na_cor as f

JOGO = Path.home() / "Jogos/_prova-cong-pc3"  # copia da montagem de 368; so leitura
TPH = Path(__file__).with_name("martelos_do_norte.tph")
NOMES = [f"z0hamt{n}" for n in ("01", "02", "03", "04", "05", "06", "08", "10")]
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


@pytest.fixture(scope="module")
def j():
    return f.cb.Jogo(JOGO, f.EET)


def tiros(b):
    o, n = struct.unpack_from("<I", b, 0x64)[0], struct.unpack_from("<H", b, 0x68)[0]
    return [(o + 56 * i, b[o + 56 * i], struct.unpack_from("<H", b, o + 56 * i + 0x2A)[0]) for i in range(n)]


def desenho(j, t):
    nome = f.projeteis(j).get(t)
    q = j.k.ov.get(f"{nome}.PRO")
    b = q.read_bytes() if q else j.k.ler(nome, f.PRO) if (nome, f.PRO) in j.k.r else b""
    return b[0x104:0x10C].split(b"\0")[0].decode("latin1").upper() if len(b) > 0x10C else None  # None = tiro do proprio motor, sem .pro


def test_voam_com_desenho_de_martelo(j):
    pros = [f"pshamm{x}.pro" for x in "abgno"]
    um, dois = ({n: b[0] for n, b in rc.consertar(JOGO, TPH, (), vezes=v, juntos=pros, outros=[f"{n}.itm" for n in NOMES]).items()} for v in (1, 2))
    assert um == dois
    vistos = set()
    for n in NOMES:
        a, z = j.pega(n.upper(), f.cb.ITM), um[f"{n}.itm"]
        c = bytearray(a)
        for (o, tipo, t), (_, _, novo) in zip(tiros(a), tiros(z)):
            if tipo == 2:
                assert 344 <= t <= 348 and desenho(j, novo).startswith("PSHAMM"), n
                c[o + 0x2A:o + 0x2C] = struct.pack("<H", novo)
                vistos.add(novo)
        assert bytes(c) == z != a, n
    assert len(vistos) == 5


def test_so_estes_arremessos_estavam_sem_desenho(j):
    """arma que se joga (adaga, martelo, dardo, machado, lanca) cujo tiro tem .pro e nenhum desenho: so os martelos daqui"""
    sem = set()
    for n in j.nomes(f.cb.ITM):
        b = j.pega(n, f.cb.ITM)
        if len(b) > 0x72 and struct.unpack_from("<H", b, 0x1C)[0] in (16, 21, 24, 25, 29) and any(t == 2 and desenho(j, p) in ("", "FIREBAT") for _, t, p in tiros(b)):
            sem.add(n.lower())
    assert sem == set(NOMES)
