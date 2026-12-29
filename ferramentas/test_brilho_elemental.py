"""o desenho por cima anda junto com o da escola: mesmos quadros e ciclos, centro no mesmo ponto, miolo quase vazio"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brilho_elemental as b


def orbe(lado=41, raio=12):
    yy, xx = np.mgrid[:lado, :lado]
    d = np.hypot(yy - lado // 2, xx - lado // 2)
    return np.stack([np.clip(1.3 - d / raio, 0, 1) * c for c in (200, 40, 255)], 2)


def test_ida_e_volta_do_bam():
    q = orbe()
    fs, ciclos = b.abrir(b.gravar([(q, 20, 20), (q[:30], 20, 9)], [[0, 1], [1]]))
    assert ciclos == [[0, 1], [1]] and [(f.shape[:2], x, y) for f, x, y in fs] == [((41, 41), 20, 20), ((30, 41), 20, 9)]
    assert abs(fs[0][0] - q)[q.max(2) > 12].max() < 24


def test_fogo_sobe_da_forma_e_poupa_o_miolo():
    q = orbe()
    cima, ciclos = b.misturar(([(q, 20, 20)] * 13, [[0], list(range(12)), [12]]), b.ELEMENTOS["fg"])
    M = b.ELEMENTOS["fg"][0] + 4
    assert ciclos == [[0], list(range(12)), [12]] and all((x, y) == (20 + M, 20 + M) for _, x, y in cima)
    f = np.mean([c[0].max(2) for c in cima[:12]], 0)
    acima, miolo, abaixo = f[M - 8:M + 8, M + 10:M + 31].mean(), f[M + 18:M + 23, M + 18:M + 23].mean(), f[M + 40:, :].mean()
    assert acima > 2 * miolo and acima > 10 * abaixo
    assert (cima[0][0] == cima[12][0]).all() and (cima[0][0] != cima[6][0]).any()  # a turbulencia fecha a volta em 12
