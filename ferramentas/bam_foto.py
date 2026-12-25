#!/usr/bin/env python3
"""bam_foto.py - le BAM V1 (e BAMC) sem o jogo: quadros(bytes) -> ciclos, quadro(bytes, n) -> imagem RGBA."""
import struct
import zlib

from PIL import Image


def abre(b):
    return zlib.decompress(b[12:]) if b[:4] == b"BAMC" else b


def ciclos(b):
    """[[numeros dos quadros] de cada ciclo]"""
    b = abre(b)
    nf, nc, _, of, _, ol = struct.unpack_from("<HBBIII", b, 8)
    out = []
    for i in range(nc):
        n, p = struct.unpack_from("<HH", b, of + 12 * nf + 4 * i)
        out.append(list(struct.unpack_from(f"<{n}H", b, ol + 2 * p)))
    return out


def cru(b, n):
    """((largura, altura), pontos, paleta RGB) do quadro n"""
    b = abre(b)
    _, _, rle, of, op, _ = struct.unpack_from("<HBBIII", b, 8)
    w, h, _, _, d = struct.unpack_from("<HHhhI", b, of + 12 * n)
    pal = [(b[op + 4 * i + 2], b[op + 4 * i + 1], b[op + 4 * i]) for i in range(256)]
    p = d & 0x7FFFFFFF
    if d >> 31:
        return (w, h), bytes(b[p:p + w * h]), pal
    dados = bytearray()
    while len(dados) < w * h:
        x = b[p]
        p += 1
        if x == rle:
            dados += bytes([x]) * (b[p] + 1)
            p += 1
        else:
            dados.append(x)
    return (w, h), bytes(dados[:w * h]), pal


def quadro(b, n):
    tam, px, pal = cru(b, n)
    im = Image.new("RGBA", tam)
    im.putdata([(0, 0, 0, 0) if x == 0 else (*pal[x], 255) for x in px])
    return im
