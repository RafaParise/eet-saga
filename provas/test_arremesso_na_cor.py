"""arremesso_na_cor.py (P298): a arma no ar tem as cores da mao, so o numero do tiro muda no item, e o tiro novo herda as imunidades do antigo"""
import struct
from pathlib import Path

import arremesso_na_cor as a
import flecha_na_cor as f
import pytest
import roteiro_consertado as rc

JOGO = Path.home() / "Jogos/_prova-cong-pc3"  # copia da montagem de 368, sem nada meu por cima; so leitura
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


@pytest.fixture(scope="module")
def j():
    return f.cb.Jogo(JOGO, f.EET)


def test_a_conta(j):
    sim, fora = a.armas(j)
    assert len(sim) >= 48 and {"DAGG05", "AX1H04", "SPER04", "AX1H10"} <= set(sim) and set(fora) <= {"Z0AX1HCK", "Z0DAGG81", "Z0DAGGPF"}


def test_instalado(j, tmp_path):
    texto, sim, _ = a.componente(j)
    (tmp_path / "x.tph").write_text(texto)
    barra = f.barram(j, {c[0] for c in sim.values()})
    quem = sorted({x for l in barra.values() for x in l})
    nomes = [f"uva{i:02d}.pro" for i in range(texto.count("ADD_PROJECTILE"))]
    saem = [f"{n.lower()}.itm" for n in sim] + quem + nomes + ["projectl.ids"]
    um, dois = ({n: b[0] for n, b in rc.consertar(JOGO, tmp_path / "x.tph", (), vezes=v, outros=saem).items()} for v in (1, 2))
    assert um == dois
    ids = {int(x[0], 0) + 1: x[1].lower() for x in (l.split() for l in um["projectl.ids"].decode("latin1").splitlines()) if len(x) > 1 and x[0][:1].isdigit()}
    velhos, novo_de = f.projeteis(j), {}
    for n, (t, bam, lam, cl, cabo, cc) in sim.items():
        antes, z = j.pega(n, f.cb.ITM), um[f"{n.lower()}.itm"]
        oa, na = struct.unpack_from("<IH", antes, 0x64)
        c = bytearray(antes)
        for o in range(oa, oa + 56 * na, 56):
            if antes[o] == 2:
                novo = struct.unpack_from("<H", z, o + 0x2A)[0]
                c[o + 0x2A:o + 0x2C] = z[o + 0x2A:o + 0x2C]
                p, q = um[ids[novo] + ".pro"], bytearray(a.pro(j, velhos[t]))
                q[0x104:0x10C] = bam.encode().ljust(8, b"\0")
                q[lam], q[cabo] = cl, cc
                assert bytes(q) == p and novo != t, n
                mao = a.cores(antes)
                assert (p[lam], p[cabo]) == (mao[21], mao[20]), n
                novo_de.setdefault(t, set()).add(novo)
        assert bytes(c) == z, n
    for x in quem:  # quem barrava ou devolvia o antigo faz o mesmo com cada novo, e nada alem disso
        tem = {(struct.unpack_from("<H", b, o)[0], struct.unpack_from("<i", b, o + 8)[0] + 1) for b in (um[x],) for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48)}
        for op in (83, 197):
            for t, ns in novo_de.items():
                assert {n for n in ns if (op, n) in tem} == (ns if (op, t) in tem else set()), (x, op, t)
