"""flecha_na_cor.py (P296): so os pontos da flecha mudam de faixa, toda flecha tem cor, a mao e o ar tem o mesmo numero, e o tiro novo herda as imunidades"""
import re
import struct
from pathlib import Path

import flecha_na_cor as f
import numpy as np
import pytest

JOGO = Path.home() / "Jogos/_prova-cong-pc3"  # copia da montagem de 368, sem nada meu por cima; so leitura
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo com o componente 1070")


@pytest.fixture(scope="module")
def j():
    return f.cb.Jogo(JOGO, f.EET)


def test_so_a_flecha_muda_de_faixa():
    arco = np.array([[0, 52, 0], [0, 63, 0]], np.uint8)  # o arco tambem usa o couro: esse ponto fica
    com = np.array([[52, 52, 4], [63, 63, 5]], np.uint8)
    novo, *_ = f.quadro((com, 1, 1), (arco, 1, 1))
    assert novo.tolist() == [[20, 52, 31], [25, 63, 33]]


@precisa
def test_os_arcos(j):
    a = f.arcos(j)
    assert len(a) == 64
    for n, b in list(a.items())[::9]:
        novo, velho = f.gc.le_quadros(b), f.gc.le_quadros(j.k.ov[n].read_bytes())
        assert novo[1] == velho[1] and novo[2] == velho[2]
        for (x, *cx), (y, *cy) in zip(novo[0], velho[0]):
            d = x != y
            assert cx == cy and set(y[d]) <= {52, 63, 4, 5} and set(x[d]) <= {20, 25, 31, 33}


@precisa
def test_a_mao_e_o_ar_com_a_mesma_cor(j):
    texto, cs = f.componente(j)
    ids = f.projeteis(j)
    tiros = {nome: (int(h), int(p)) for nome, p, h in re.findall(r"~univo_tiro/(\\w+)\\.pro~\\n    WRITE_BYTE 0x126 (\\d+)\\n    WRITE_BYTE 0x128 (\\d+)".replace("\\\\", "\\"), texto)}
    assert len(tiros) == texto.count("ADD_PROJECTILE") >= 30
    com = {n: c for n, c in cs.items() if c}
    assert len(com) >= 95 and all(n in com for n in ("AROW01", "AROW08", "BOLT01", "XAROW11"))
    for n, (t, h, p, novo) in com.items():
        bloco = texto.split(f"~{n.lower()}.itm~ BEGIN")[1].split("BUT_ONLY")[0]
        assert re.findall(r"parameter1 = (\d+) parameter2 = (1[78])", bloco) == [(str(h), "17"), (str(p), "18")], n
        if novo:
            assert tiros[re.search(r"uv_t_(\w+)", bloco)[1]] == (h, p), n
        else:
            q = j.k.ov.get(f"{ids[t]}.PRO")
            assert f.cor_do_tiro(q.read_bytes() if q else j.k.ler(ids[t], f.PRO)) == (h, p), n


@precisa
def test_quem_fica_de_fora_nao_e_flecha(j):
    ids = f.projeteis(j)
    for n, c in (f.cores(j) | f.cores(j, f.VIROTE)).items():
        if c is None:
            b = j.pega(n, f.cb.ITM)
            oa, na = struct.unpack_from("<IH", b, 0x64)
            for i in range(na):
                q = j.k.ov.get(f"{ids.get(struct.unpack_from('<H', b, oa + 56 * i + 0x2A)[0])}.PRO")
                assert not q or q.read_bytes()[0x104:0x10C].split(b"\0")[0].upper() not in (b"ARARROW", b"BOLT", b"SPFLMARR"), n


@precisa
def test_a_aljava_mostra_a_flecha_que_da(j):
    cs = f.cores(j) | f.cores(j, f.VIROTE)
    assert set(f.DADA) <= set(cs)
    for n, flecha in f.DADA.items():
        assert cs[n][1:3] == cs[flecha][1:3] and cs[n][3], n
        nivel = lambda x: struct.unpack_from("<I", j.pega(x, f.cb.ITM), 0x60)[0]  # noqa: E731
        assert nivel(n) == nivel(flecha), n  # +1 com +1, +2 com +2


@precisa
def test_o_virote_na_besta(j):
    b = f.bestas(j)
    assert len(b) >= 25
    for n, d in [*list(b.items())[::5], *((n, b[n]) for n in ("WQLCBSX.BAM", "WPLCBSX.BAM", "WPMCBSXE.BAM"))]:
        novo, velho = f.gc.le_quadros(d), f.gc.le_quadros(j.pega(n[:-4], f.cb.BAM))
        assert novo[1] == velho[1]
        depois = {i for c in velho[1] for i in c[len(c) // 2:]}
        for i, ((x, *cx), (y, *cy)) in enumerate(zip(novo[0], velho[0])):
            d = x != y
            assert cx == cy and not (d.any() and i in depois), (n, i)  # atirou, o virote saiu
            assert set(x[d]) <= {20, 31} and all(52 <= v < 64 for v in y[d]), (n, i)  # so por cima da coronha
        mira = velho[1][6 if n[7:8] == "E" else 2][4] if n[:2] == "WP" else velho[1][4][5]  # de lado, na posicao da mira
        assert (novo[0][mira][0] == 20).sum() >= 4, n
