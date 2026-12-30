"""P125: o desenho da arma guardada (sem jogo nenhum) e a biblioteca que o mostra."""
import struct
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bam_foto  # noqa: E402
import guardadas as g  # noqa: E402

PAL = bytes(1024)


def espada():
    m = np.zeros((40, 12), np.uint8)
    m[2:30, 5:7] = 60   # lamina
    m[33:38, 5:7] = 90  # cabo, com um vao de tres pontos onde a mao tapava
    return m


def test_o_vao_da_mao_no_cabo_some():
    r, _ = g.reta([([(espada(), 6, 60)], [[0]])], [{0: (0, -50)}])
    cheias = np.nonzero(r.any(0))[0]
    assert (np.diff(cheias) == 1).all()


def test_o_cabo_e_a_ponta_perto_do_corpo():
    r, _ = g.reta([([(espada(), 6, 60)], [[0]])], [{0: (0, -20)}])  # cabo em y = -27 a -22, lamina em -58 a -30; peito em -14
    assert 90 in r[:, :r.shape[1] // 4] and 90 not in r[:, r.shape[1] // 2:]


def test_costas_atras_de_quem_olha_para_nos_e_na_frente_de_quem_esta_de_costas():
    fundo = [g.na_tela(np.array(g.COSTAS[0]), d)[1] for d in range(9)]
    assert fundo[0] < 0 < fundo[8]


def gd(lugar):
    r, s = g.reta([([(espada(), 6, 60)], [[0]])], [{0: (0, -20)}])
    cab = [[(0, -50), (1, -50), (0, -48), (0, -50)] for _ in range(9)]
    return g.grava(*g.guardada(r, s, lugar, cab, 0), PAL)


@pytest.mark.parametrize("lugar", [g.COSTAS, g.CINTURA, g.CINTURA_O])
def test_cada_direcao_tem_um_lado_so_e_um_quadro_por_quadro_do_corpo(lugar):
    c = bam_foto.ciclos(gd(lugar))
    assert len(c) == 18 and all(sorted((len(c[d]), len(c[9 + d]))) == [0, 4] for d in range(9))


def test_a_arma_das_costas_encosta_em_cada_corpo():
    """de lado (direcao 4, de frente para a esquerda) a arma fica logo depois da borda medida das costas, no corpo largo e no estreito"""
    r, s = g.reta([([(espada(), 6, 60)], [[0]])], [{0: (0, -20)}])
    for borda in (.05, .17, .39):
        q, c = g.guardada(r, s, g.COSTAS, [[(0, -50)]] * 9, 0, borda)
        m, cx, _ = q[c[9 + 4][0]]
        x = np.nonzero(m.any(0))[0] - cx
        assert abs(x.mean() - 50 * (borda + g.FOLGA)) < 1.5


def test_o_escudo_nas_costas_fica_de_pe_e_estreita_de_lado():
    m = np.full((30, 20), 7, np.uint8)
    q, c = g.guardada(*g.face([(m, 0, 0), (m[:, :5], 0, 0)]), g.ESCUDO, [[(0, -50)]] * 9, 0, .1)
    lado = [q[(c[d] or c[9 + d])[0]][0].shape for d in range(9)]
    assert all(abs(h - 30) <= 1 for h, _ in lado)
    assert lado[0][1] == lado[8][1] >= 19 and lado[4][1] <= 7
    assert c[0] and c[9 + 8]  # atras de quem olha para nos, na frente de quem esta de costas


def test_corpo_antigo_tem_dezesseis_direcoes_e_as_impares_so_andam():
    e = [(np.full((9, 9), 5, np.uint8), 4, 50)]
    arq = {m + l: (e, [[0] * (3 if (i % 8 > 4) == bool(l) else 0) for i in range(n)]) for m, n in (("G1", 72), ("W2", 8), ("CA", 64), ("SA", 8), ("SX", 8)) for l in ("", "E")}
    arq["W2E"] = (e, [[0] * 3] * 8)
    f = g.fila_velha(arq)
    assert [len(x) for x in f] == [57 if d % 2 == 0 else 3 for d in range(16)]
    r, s = g.reta([([(espada(), 6, 60)], [[0]])], [{0: (0, -20)}])
    c = g.guardada(r, s, g.CINTURA, f, [0] * 16)[1]
    assert len(c) == 32 and all(sorted((len(c[d]), len(c[16 + d]))) == [0, len(f[d])] for d in range(16))
    assert c[16 + 4] and c[12]  # na cintura do lado esquerdo: a vista de quem olha para a esquerda, tapada pelo corpo de quem olha para a direita


def test_desenho_repetido_entra_uma_vez_e_se_le_de_volta():
    b = gd(g.CINTURA)
    n = struct.unpack_from("<H", b, 8)[0]
    assert len({struct.unpack_from("<I", b, 24 + 12 * i + 8)[0] for i in range(1, n)}) <= 9
    assert all(bam_foto.quadro(b, i).getbbox() for i in range(1, n))


def test_a_biblioteca_compila_e_nao_mexe_em_outro_programa(tmp_path):
    import os
    import subprocess

    import gestos
    so = gestos.compilar(tmp_path / "gestos.so")
    if not so:
        pytest.skip("sem gcc")
    assert subprocess.run(["/bin/echo", "oi"], env={**os.environ, "LD_PRELOAD": str(so)}, capture_output=True, text=True).stdout == "oi\n"
