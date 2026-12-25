"""chapeu_antigo.py com cabeças de mentira: nenhum desenho do jogo."""
import numpy as np

import chapeu_antigo as m
from estocada_antiga import Bam


def cabeca(alto, dy=0, dx=0, cor=70):
    y, x = np.mgrid[0:alto, -4:5]
    return y.ravel() + dy, x.ravel() + dx, np.full(y.size, cor, np.uint8)


def test_prega_pelo_topo_mesmo_com_elmo_que_cobre_o_rosto():
    assert m.forma(cabeca(14, -50, 7), cabeca(8, -40, 0), no_topo=True)[1:] == (-10, 7)


def test_o_casco_larga_os_chifres():
    y, x, c = cabeca(8)
    chifre = (np.r_[y, [-5, -5]], np.r_[x, [-9, 9]], np.r_[c, np.array([12, 12], np.uint8)])
    assert m.casco(chifre)[0].min() == 0


def test_espelho_vai_e_volta():
    p = cabeca(5, -30, 3)
    assert (m.espelho(m.espelho(p))[1] == p[1]).all() and m.espelho(p)[1].mean() == -3


def test_quadro_guarda_o_lugar():
    q, cx, cy = m.quadro(cabeca(5, -30, 3), 2, 1, 0)
    assert q.shape == (5, 9) and (cx, cy) == (0, 28)


def test_marcador_de_um_ponto_nao_ganha_chapeu():
    class B:
        transp, paleta, quadros, ciclos = 0, bytes(1024), [0, 1], [[0], [1]] * 4

        def __init__(self, *ps):
            self.ps = ps

        def pontos(self, k):
            return self.ps[k]
    ponto = tuple(np.array([v]) for v in (0, 0, 70))
    elmo, chapeu = B(cabeca(8, -50), cabeca(8, -50)), B(cabeca(12, -54), cabeca(12, -54))
    elmo.ciclos = chapeu.ciclos = [[0]] * 9
    ler = {"WPSH0W2": B(cabeca(8, -40), ponto), "WQLH0A1": elmo, "WQLMHA1": chapeu}.get
    b = Bam(m.velho(ler, "MH", "WPS", "W2", chapeu)[0])
    assert len(b.pontos(0)[0]) > 50 and len(b.pontos(1)[0]) == 0
