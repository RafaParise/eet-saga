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
