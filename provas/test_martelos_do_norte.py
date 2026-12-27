"""martelos_do_norte.tph (P298): cada martelo do Icewind Dale 2 tem tiro proprio com o desenho e a cor dele, so esses 2 bytes do item mudam, e nenhum arremesso da saga fica sem desenho"""
import struct
import sys
from pathlib import Path

import pytest
import roteiro_consertado as rc

import flecha_na_cor as f
import bam_foto
import gerar_aparencias as g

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


def paleta(b):
    b = bam_foto.abre(b)
    return [struct.unpack_from("<I", b, struct.unpack_from("<I", b, 0x10)[0] + 4 * i)[0] for i in range(256)]


def cores(b):
    """{lugar: cor} do efeito 7 que vale com a arma na mao"""
    fx, (i, n) = struct.unpack_from("<I", b, 0x6A)[0], struct.unpack_from("<HH", b, 0x6E)
    es = [fx + 48 * k for k in range(i, i + n)]
    return {struct.unpack_from("<I", b, o + 8)[0]: struct.unpack_from("<I", b, o + 4)[0] for o in es if struct.unpack_from("<H", b, o)[0] == 7}


def tintas(b):
    return sum(struct.unpack_from("<H", b, o)[0] == 51 for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48))


def test_voam_com_o_desenho_e_a_cor_da_mao(j):
    pros = [f"pshamm{x}.{e}" for x in "abgno" for e in ("pro", "bam")]
    novos = [n.replace("z0", "uv") for n in NOMES]
    saem = [f"{n}.itm" for n in NOMES] + [f"{n}.{e}" for n in novos for e in ("pro", "bam")] + ["projectl.ids"]
    um, dois = ({n: b[0] for n, b in rc.consertar(JOGO, TPH, (), vezes=v, juntos=pros, outros=saem).items()} for v in (1, 2))
    assert um == dois
    ids = {x[1].lower(): int(x[0], 0) + 1 for x in (l.split() for l in um["projectl.ids"].decode("latin1").splitlines()) if len(x) > 1 and x[0][:1].isdigit()}
    tons = g.degrades(g.Fonte(JOGO))
    antes = paleta((JOGO / "override/PSHAMMA.bam").read_bytes())
    autor = dict(zip((344, 345, 346, 347, 348), "ABGNO"))
    for n, v in zip(NOMES, novos):
        a, z = j.pega(n.upper(), f.cb.ITM), um[f"{n}.itm"]
        c, velho = bytearray(a), None
        for o, tipo, t in tiros(a):
            if tipo == 2:
                velho = t
                c[o + 0x2A:o + 0x2C] = struct.pack("<H", ids[v])
        if n == "z0hamt10":  # e a tinta (51) que deixava o dourado quase preto na mao
            assert len(z) == len(a) - 48 and cores(z) == cores(a) and tintas(a) == 1 and tintas(z) == 0 and [x[2] for x in tiros(z)] == [ids[v], tiros(a)[1][2]]
        else:
            assert bytes(c) == z != a, n  # so o numero do tiro muda no item
        p, q = bytearray((JOGO / f"override/PSHAMM{autor[velho]}.pro").read_bytes()), um[f"{v}.pro"]
        p[0x100] &= 0xFE
        p[0x104:0x10C] = v.encode()
        p[0x11C:0x124] = bytes(8)
        assert bytes(p) == q, n
        cor, pal = cores(a), paleta(um[f"{v}.bam"])
        cabe = lambda c: {r << 16 | gg << 8 | b for r, gg, b in tons[c]}  # noqa: E731
        assert {pal[i] for i in (12, 13, 14, 34, 35, 36, 37, 38, 39, 40, 96)} <= cabe(cor[21]), n
        assert {pal[i] for i in (32, 72, 78, 88, 95, 151, 154, 156)} <= cabe(cor[20]), n
        assert sum(x != y for x, y in zip(pal, antes)) <= 19


def test_ninguem_barra_os_tiros_antigos(j):
    """efeitos 83 e 197 guardam o numero menos 1: se alguem barrasse o PSHAMM, o tiro novo teria de herdar"""
    velhos = {n - 1 for n, x in f.projeteis(j).items() if x.startswith("PSHAMM")}
    assert len(velhos) == 5
    for ext, tp in ((".ITM", f.cb.ITM), (".SPL", 0x3EE)):
        for n in {x[:-4] for x in j.k.ov if x.endswith(ext)} | {n for n, y in j.k.r if y == tp}:
            b = j.k.ov[n + ext].read_bytes() if n + ext in j.k.ov else j.k.ler(n, tp)
            if len(b) > 0x72:
                for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48):
                    assert not (struct.unpack_from("<H", b, o)[0] in (83, 197) and struct.unpack_from("<I", b, o + 8)[0] in velhos), n


def test_so_estes_arremessos_estavam_sem_desenho(j):
    """arma que se joga (adaga, martelo, dardo, machado, lanca) cujo tiro tem .pro e nenhum desenho: so os martelos daqui"""
    sem = set()
    for n in j.nomes(f.cb.ITM):
        b = j.pega(n, f.cb.ITM)
        if len(b) > 0x72 and struct.unpack_from("<H", b, 0x1C)[0] in (16, 21, 24, 25, 29) and any(t == 2 and desenho(j, p) in ("", "FIREBAT") for _, t, p in tiros(b)):
            sem.add(n.lower())
    assert sem == set(NOMES)
