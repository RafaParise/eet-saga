"""Testes do cursor_iwd2.py com desenho inventado."""
import struct
import zlib

import numpy as np
import pytest
from cursor_iwd2 import TEXTO, contraste, moldura, pvrz, serve
from estocada_antiga import escrever


def bam(n, cx=1):
    q = np.ones((4, 4), np.uint8)
    return escrever([(q, cx, 1)] * n, [[i] for i in range(n)], bytes(1024), 0)


def test_so_serve_com_48_e_o_clique_dentro():
    assert serve(bam(48)) == ""
    assert "47 ciclos" in serve(bam(47))
    assert "fora" in serve(bam(48, cx=9))


def test_a_moldura_vai_e_volta_pelo_pvrz():
    from PIL import Image
    borda, miolo = [(189, 170, 115), (222, 214, 165), (99, 97, 74)], (165, 162, 123)
    im = moldura(borda, miolo)
    d = pvrz(im)
    bruto = zlib.decompress(d[4:])
    assert len(bruto) == struct.unpack("<I", d[:4])[0] == 52 + 512 * 512
    volta = np.asarray(Image.frombytes("RGBA", (512, 512), bruto[52:], "bcn", 3)).astype(int)
    assert (volta[..., 3] == im[..., 3]).all()
    pintado = im[..., 3] > 0
    assert abs(volta - im)[pintado].max() <= 8
    assert volta[256, 256, 3] == 255 and volta[256, 80, 3] == 0  # o centro que o motor estica, e o vazio entre ele e o anel


def test_as_duas_leituras_do_motor_caem_dentro_da_linha():
    im = moldura([(1, 1, 1), (2, 2, 2), (3, 3, 3)], (9, 9, 9))
    for eixo in (im[:, 256], im[256]):
        for k in range(1, 127):  # ponto da tela k: o motor le em 4k (divisa) ou 4k+2 (meio), e o arredondamento cai de um lado ou do outro
            for centro in (4 * k, 4 * k + 2):
                assert (eixo[centro - 1] == eixo[centro]).all(), (k, centro)


def test_bloco_de_tres_cores_e_recusado():
    im = np.zeros((4, 4, 4), np.uint8)
    im[0, 0], im[0, 1] = (255, 0, 0, 255), (0, 255, 0, 255)
    with pytest.raises(ValueError):
        pvrz(im)


def test_o_fundo_preto_do_iwd2_nao_serve_ao_texto_do_motor():
    assert contraste((22, 21, 14), TEXTO) < 1.5 and contraste((165, 162, 123), TEXTO) > 4.5
