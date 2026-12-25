"""Testes do cursor_iwd2.py com desenho inventado."""
import numpy as np
from cursor_iwd2 import serve
from estocada_antiga import escrever


def bam(n, cx=1):
    q = np.ones((4, 4), np.uint8)
    return escrever([(q, cx, 1)] * n, [[i] for i in range(n)], bytes(1024), 0)


def test_so_serve_com_48_e_o_clique_dentro():
    assert serve(bam(48)) == ""
    assert "47 ciclos" in serve(bam(47))
    assert "fora" in serve(bam(48, cx=9))
