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
    assert len(sim) >= 53 and {"DAGG05", "AX1H04", "SPER04", "AX1H10", "Z0DAGG81", "UDART3A"} <= set(sim) and set(fora) == {"Z0AX1HCK", "OHNHAMM1"} and {"AEGIS", "HAMM06", "UVHAMM2"} <= set(sim) and not set(sim) & a.NORTE


def test_instalado(j, tmp_path):
    texto, sim, _, bams = a.componente(j)
    (tmp_path / "x.tph").write_text(texto)
    barra = f.barram(j, {c[0] for c in sim.values()})
    quem = sorted({x for l in barra.values() for x in l})
    nomes = [f"uva{i:02d}.pro" for i in range(texto.count("ADD_PROJECTILE"))]
    saem = [f"{n.lower()}.itm" for n in sim] + quem + nomes + ["projectl.ids"]
    um, dois = ({n: b[0] for n, b in rc.consertar(JOGO, tmp_path / "x.tph", (), vezes=v, juntos=[f"pshamm{x}.pro" for x in "abgno"], outros=saem).items()} for v in (1, 2))
    assert um == dois
    ids = {int(x[0], 0) + 1: x[1].lower() for x in (l.split() for l in um["projectl.ids"].decode("latin1").splitlines()) if len(x) > 1 and x[0][:1].isdigit()}
    novo_de = {}
    for n, (t, molde, bam, tinta) in sim.items():
        antes, z = j.pega(n, f.cb.ITM), um[f"{n.lower()}.itm"]
        oa, na = struct.unpack_from("<IH", antes, 0x64)
        c = bytearray(antes)
        for o in range(oa, oa + 56 * na, 56):
            if antes[o] == 2:
                novo = struct.unpack_from("<H", z, o + 0x2A)[0]
                c[o + 0x2A:o + 0x2C] = z[o + 0x2A:o + 0x2C]
                p, q = um[ids[novo] + ".pro"], bytearray(a.pro(j, molde))
                q[0x104:0x10C] = (bam or ids[novo]).encode().ljust(8, b"\0")
                if bam:
                    for onde, cor in tinta:
                        q[onde] = cor
                else:
                    q[0x100] &= 0xFE
                    q[0x11C:0x124] = bytes(8)
                    assert ids[novo].upper() + ".BAM" in bams, n
                assert bytes(q) == p and novo != t, n
                mao = a.cores(antes)
                assert [cor for _, cor in tinta] == ([mao[21], mao[20]] if tinta else []) and (tinta or t in a.SEM_DESENHO), n
                novo_de.setdefault(t, set()).add(novo)
        assert bytes(c) == z, n
    for x in quem:  # quem barrava ou devolvia o antigo faz o mesmo com cada novo, e nada alem disso
        tem = {(struct.unpack_from("<H", b, o)[0], struct.unpack_from("<i", b, o + 8)[0] + 1) for b in (um[x],) for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48)}
        for op in (83, 197):
            for t, ns in novo_de.items():
                assert {n for n in ns if (op, n) in tem} == (ns if (op, t) in tem else set()), (x, op, t)


def test_martelo_repintado(j):
    """so os pontos da cabeca e do cabo mudam na paleta, e viram tons das cores pedidas"""
    import bam_foto
    velho, novo = bam_foto.abre(j.pega("PSHAMMA", f.cb.BAM)), a.martelo(j, 80, 57)
    p = struct.unpack_from("<I", velho, 0x10)[0]
    muda = {(i - p) // 4 for i in range(len(velho)) if velho[i] != novo[i]}
    assert len(velho) == len(novo) and muda <= set(a.CABECA) | set(a.CABO) and len(muda) >= 18
    tons = a.g.degrades(a.SimpleNamespace(k=j.k))
    assert (novo[p + 4 * 37 + 2], novo[p + 4 * 37 + 1], novo[p + 4 * 37]) == tuple(tons[80][5])


def test_dardo_novo_com_as_duas_cores_entra(j, monkeypatch):
    """os dardos do P300 nascem com o efeito 7 nos lugares 21 e 20"""
    b = bytearray(j.pega("Z0DART96", f.cb.ITM))
    fx, (i, n) = struct.unpack_from("<I", b, 0x6A)[0], struct.unpack_from("<HH", b, 0x6E)
    assert "Z0DART96" not in a.armas(j)[0]
    efeito = lambda lugar, cor: struct.pack("<HBBII", 7, 1, 0, cor, lugar) + bytes([2, 0]) + bytes(34)  # noqa: E731
    b[0x6E:0x72] = struct.pack("<HH", (len(b) - fx) // 48, 2)
    b += efeito(21, 80) + efeito(20, 57)
    pega = j.pega
    monkeypatch.setattr(j, "pega", lambda nome, tipo: bytes(b) if nome == "Z0DART96" else pega(nome, tipo))
    assert a.armas(j)[0]["Z0DART96"] == (35, "DART", "DART", ((0x124, 80), (0x128, 80)))


def test_nenhum_arremesso_fica_com_tiro_sem_desenho(j):
    """os tiros que o motor aceita e nao desenha (29 e 34) so em quem esta na lista"""
    achados = {t: set() for t in a.SEM_DESENHO}
    for n in j.nomes(f.cb.ITM):
        b = j.pega(n, f.cb.ITM)
        if len(b) > 0x72:
            oa, na = struct.unpack_from("<IH", b, 0x64)
            for i in range(na):
                if (t := struct.unpack_from("<H", b, oa + 56 * i + 0x2A)[0]) in achados:
                    achados[t].add(n)
    assert achados == {t: set(q) for t, q in a.SEM_DESENHO.items()}
