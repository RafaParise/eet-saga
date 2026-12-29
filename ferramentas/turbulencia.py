"""turbulencia.py - P343: a mancha de ruido que o fogo e os outros desenhos usam"""
import numpy as np
from PIL import Image


def ruido(lado=96, semente=343):
    """turbulencia de 0 a 1 que emenda dos quatro lados"""
    r, out, peso = np.random.default_rng(semente), np.zeros((lado, lado)), 0
    for n, p in ((8, 1.0), (16, 0.7), (32, 0.4)):
        g = np.pad(r.random((n, n)), 2, mode="wrap")
        k = lado // n
        g = np.asarray(Image.fromarray(g.astype(np.float32), "F").resize((g.shape[1] * k, g.shape[0] * k), Image.Resampling.BICUBIC))
        out, peso = out + p * g[2 * k:-2 * k, 2 * k:-2 * k], peso + p
    out = out / peso
    return ((out - out.min()) / (out.max() - out.min())).clip(0, 1)
