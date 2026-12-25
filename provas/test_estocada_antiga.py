"""estocada_antiga.py com espadas de mentira: nenhum desenho do jogo."""
import numpy as np

import estocada_antiga as m


def espada(ponta_para_cima, dy=0, dx=0):
    """12 pixels na vertical: 9 de lâmina (cor 70) e 3 de punho (cor 12)"""
    ys = np.arange(12)
    cor = np.where(ys < 9, 70, 12) if ponta_para_cima else np.where(ys >= 3, 70, 12)
    return ys + dy, np.zeros(12, int) + dx, cor.astype(np.uint8)


def test_acha_o_deslocamento():
    v, dy, dx = m.encaixe(espada(True, 7, -4), espada(True))
    assert (v, dy, dx) == (1.0, 7, -4)


def test_de_ponta_cabeca_nao_serve():
    assert m.encaixe(espada(True), espada(False))[0] < 0.5 < m.encaixe(espada(True), espada(True))[0]


def test_bam_escrito_se_le_igual():
    q = np.array([[0, 5, 6], [7, 0, 9]], np.uint8)
    vazio = np.zeros((1, 1), np.uint8)
    b = m.Bam(m.escrever([(q, 1, 2), (vazio, 0, 0)], [[0, 1, 0], [1]], bytes(1024), 0))
    assert b.ciclos == [[0, 1, 0], [1]] and b.quadros[0][1:] == (1, 2) and (b.quadros[0][0] == q).all()
    assert sorted(zip(*[x.tolist() for x in b.pontos(0)])) == [(-2, 0, 5), (-2, 1, 6), (-1, -1, 7), (-1, 1, 9)] and not len(b.pontos(1)[0])
