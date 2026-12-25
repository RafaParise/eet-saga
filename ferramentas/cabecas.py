#!/usr/bin/env python3
"""cabecas.py - P119, P134, P143: cabeca propria por raca e sexo, em tres dimensoes, desenhada nas nove direcoes do jogo com as faixas de tinta dele.

Cabeca = lista de bolas achatadas (parte da tinta, centro x y z, raios x y z), medida em raios de cabeca: x = lado, y = frente, z = cima.
O lugar da cabeca em cada quadro vem do ELMO do jogo, que tem um quadro para cada quadro do corpo (conferido em 24/12/2026).
Partes: 0 metal (presas), 3 pele, 6 cabelo; tom 0 claro a 11 escuro. Uso: python3 ferramentas/cabecas.py folha SAIDA.png JOGO
"""
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

METAL, PELE, CABELO = 0, 3, 6
OLHO = -1  # ponto escuro
CAMERA = math.radians(35)  # quanto a camera olha de cima


def par(parte, x, y, z, a, b, c):
    return [(parte, x, y, z, a, b, c), (parte, -x, y, z, a, b, c)]


def olhos(x=.38, y=.86, z=.12, r=.17):
    return par(OLHO, x, y, z, r, r, r)


CRANIO = [(PELE, 0, 0, 0, .86, .92, 1)]
CACHOS = [(CABELO, 0, -.18, .3, .98, .96, .88)]
CABECAS = {
    "gnomo": CRANIO + CACHOS + olhos() + [(PELE, 0, 1.15, -.12, .32, .5, .32), (CABELO, 0, .55, -.85, .62, .5, .62), (CABELO, 0, .7, -1.35, .32, .32, .5)] + par(PELE, .98, 0, .05, .3, .2, .36),
    "gnoma": CRANIO + CACHOS + olhos() + [(PELE, 0, 1.05, -.12, .24, .36, .24), (CABELO, 0, -.75, .95, .5, .5, .5)] + par(CABELO, .85, -.2, -.5, .32, .42, .75) + par(PELE, .98, .15, .05, .26, .18, .32),
    "meio-orc": CRANIO + [(CABELO, 0, -.3, .45, .9, .85, .72), (PELE, 0, .5, -.55, .74, .6, .5), (PELE, 0, 1, -.1, .3, .25, .22), (PELE, 0, .75, .35, .7, .28, .18)] + olhos(z=.14) + par(METAL, .36, 1.05, -.38, .13, .13, .3) + par(PELE, 1, -.05, .15, .2, .25, .42),
    "meia-orc": CRANIO + CACHOS + [(PELE, 0, .5, -.5, .62, .5, .42), (PELE, 0, .98, -.1, .24, .22, .2), (CABELO, 0, -.95, -.5, .4, .4, 1)] + olhos() + par(METAL, .3, .98, -.36, .1, .1, .22) + par(PELE, .98, -.05, .15, .18, .25, .42),
    "orc": CRANIO + [(PELE, 0, .75, -.35, .62, .62, .5), (PELE, 0, 1.3, -.22, .36, .22, .3), (CABELO, 0, -.35, .8, .3, .85, .5)] + olhos(z=.22) + par(METAL, .45, 1.15, -.4, .15, .15, .42) + par(PELE, 1.1, -.1, .4, .42, .2, .5),
    "orquisa": CRANIO + [(PELE, 0, .7, -.35, .55, .55, .42), (PELE, 0, 1.2, -.22, .3, .2, .25), (CABELO, 0, -.25, .4, .92, .9, .75), (CABELO, 0, -1, -.6, .42, .4, 1.1)] + olhos(z=.2) + par(METAL, .38, 1.05, -.38, .11, .11, .3) + par(PELE, 1.1, -.1, .35, .4, .18, .42),
    "goblin": [(PELE, 0, 0, 0, .95, .9, .82), (PELE, 0, 1.2, -.1, .22, .62, .22), (PELE, 0, .55, -.5, .55, .45, .35)] + olhos(.42, .82, .15, .2) + par(PELE, 1.05, -.15, .3, .5, .16, .3) + par(PELE, 1.45, -.3, .62, .34, .13, .22),
    "goblina": [(PELE, 0, 0, 0, .92, .88, .82), (PELE, 0, 1.1, -.1, .18, .5, .18), (CABELO, 0, -.3, .45, .85, .8, .6), (CABELO, 0, -.75, 1, .3, .3, .6)] + olhos(.42, .82, .12, .2) + par(PELE, 1.05, -.15, .3, .5, .16, .28) + par(PELE, 1.45, -.3, .6, .34, .13, .2),
    "ogro": [(PELE, 0, 0, 0, .9, .92, .92), (PELE, 0, .5, -.5, .92, .7, .55), (PELE, 0, 1, -.02, .36, .3, .28), (PELE, 0, .72, .35, .78, .3, .2), (CABELO, 0, -.4, .95, .3, .3, .5)] + olhos(z=.14, r=.13) + par(METAL, .5, 1.05, -.3, .16, .16, .36) + par(PELE, 1.02, -.1, 0, .22, .25, .34),
    "ogra": [(PELE, 0, 0, 0, .88, .9, .92), (PELE, 0, .5, -.5, .78, .62, .48), (PELE, 0, .98, -.02, .3, .26, .24), (CABELO, 0, -.25, .4, .95, .9, .76)] + par(CABELO, .85, -.35, -.65, .32, .4, .95) + olhos(z=.1, r=.12) + par(METAL, .42, 1, -.3, .12, .12, .26),
    "hobgoblin": CRANIO + [(PELE, 0, .55, -.45, .66, .55, .45), (PELE, 0, 1.02, -.05, .34, .22, .26), (CABELO, 0, -.4, .75, .4, .6, .6)] + olhos(z=.16) + par(METAL, .3, 1.02, -.42, .09, .09, .2) + par(PELE, 1.05, -.1, .3, .42, .18, .36),
    "hobgoblina": CRANIO + CACHOS + [(PELE, 0, .5, -.45, .58, .5, .4), (PELE, 0, 1, -.05, .28, .2, .22), (CABELO, 0, -.95, -.5, .38, .38, .95)] + olhos() + par(PELE, 1.05, -.1, .3, .42, .16, .34),
    "kobold": [(PELE, 0, 0, 0, .8, .85, .78), (PELE, 0, 1, -.2, .36, .75, .34), (OLHO, 0, 1.72, -.12, .15, .12, .12)] + olhos(.42, .7, .25, .17) + par(METAL, .42, .1, .95, .14, .14, .42) + par(PELE, .9, -.25, .3, .4, .16, .28),
    "kobolda": [(PELE, 0, 0, 0, .76, .82, .76), (PELE, 0, .95, -.2, .3, .7, .29), (OLHO, 0, 1.62, -.12, .13, .1, .11), (CABELO, 0, -.55, .5, .3, .5, .5)] + olhos(.4, .68, .25, .16) + par(METAL, .4, .05, .85, .1, .1, .28) + par(PELE, .88, -.25, .3, .4, .15, .28),
    "gnoll": [(PELE, 0, 0, 0, .8, .85, .85), (PELE, 0, 1.05, -.25, .4, .85, .38), (OLHO, 0, 1.85, -.12, .19, .15, .16), (CABELO, 0, -.55, .45, .42, .6, .85), (CABELO, 0, -.75, -.5, .6, .45, .95)] + olhos(.4, .72, .25, .16) + par(PELE, .68, -.15, .85, .28, .16, .42),
    "gnolla": [(PELE, 0, 0, 0, .76, .82, .82), (PELE, 0, 1, -.25, .34, .8, .33), (OLHO, 0, 1.76, -.12, .16, .13, .14), (CABELO, 0, -.6, .1, .7, .5, 1), (CABELO, 0, -.85, -.8, .5, .4, 1)] + olhos(.38, .7, .25, .16) + par(PELE, .64, -.12, .85, .24, .14, .42),
    "bugbear": [(CABELO, 0, 0, 0, 1, .95, .98), (PELE, 0, .75, -.25, .55, .5, .42), (OLHO, 0, 1.28, -.02, .22, .14, .15), (CABELO, 0, -.4, -.5, 1.15, .75, .7)] + olhos(.4, .88, .26, .15) + par(METAL, .26, 1.18, -.5, .09, .09, .22) + par(CABELO, .95, -.1, .65, .34, .2, .5),
    "bugbeara": [(CABELO, 0, 0, 0, .92, .9, .94), (PELE, 0, .72, -.25, .48, .46, .38), (OLHO, 0, 1.2, -.02, .18, .12, .13), (CABELO, 0, -.6, -.7, .85, .55, 1.15)] + olhos(.38, .84, .26, .15) + par(METAL, .22, 1.1, -.46, .07, .07, .17) + par(CABELO, .88, -.1, .65, .28, .18, .48),
    "meio-ogro": CRANIO + [(CABELO, 0, -.3, .42, .9, .86, .74), (PELE, 0, .5, -.52, .82, .65, .5), (PELE, 0, 1, -.04, .32, .27, .25), (PELE, 0, .72, .34, .74, .28, .18)] + olhos(z=.13, r=.14) + par(METAL, .42, 1.04, -.34, .11, .11, .25) + par(PELE, 1, -.08, .05, .2, .24, .34),
    "meia-ogra": CRANIO + CACHOS + [(PELE, 0, .5, -.5, .68, .55, .44), (PELE, 0, .97, -.05, .26, .23, .21), (CABELO, 0, -.9, -.6, .5, .42, 1.1)] + olhos(z=.12, r=.13) + par(METAL, .36, .98, -.34, .09, .09, .2),
    "ogro mago": [(PELE, 0, 0, 0, .9, .92, .95), (PELE, 0, .5, -.5, .82, .66, .5), (PELE, 0, 1, -.04, .34, .28, .26), (CABELO, 0, -.45, .15, .95, .75, .95), (CABELO, 0, -.7, -.7, .8, .4, .9)] + olhos(z=.14, r=.13) + par(METAL, .45, 1.04, -.32, .13, .13, .32) + par(METAL, .5, .45, 1.1, .16, .16, .5),
    "ogra maga": [(PELE, 0, 0, 0, .86, .9, .92), (PELE, 0, .48, -.48, .68, .56, .42), (PELE, 0, .97, -.05, .27, .23, .21), (CABELO, 0, -.35, .3, .95, .85, .85), (CABELO, 0, -.75, -.9, .75, .4, 1.3)] + olhos(z=.12, r=.13) + par(METAL, .36, 1, -.32, .1, .1, .22) + par(METAL, .45, .45, 1.05, .12, .12, .36),
}


@lru_cache(maxsize=None)
def desenho(nome, direcao, raio, giro=0, camera=CAMERA):
    """{(x, y): numero da paleta} da cabeca com o centro em (0, 0); raio em pontos do jogo; giro em graus no plano da tela (quem cai)"""
    a, g = math.radians(22.5 * direcao), math.radians(giro)
    sa, ca, sc, cc, sg, cg = math.sin(a), math.cos(a), math.sin(camera), math.cos(camera), math.sin(g), math.cos(g)
    lim, n = math.ceil(raio * 2.6), 4
    lado = 2 * lim + 1
    eixo = (np.arange(lado * n) + .5) / n - .5 - lim
    u, v = np.meshgrid(eixo / raio, -eixo / raio)
    u, v = u * cg - v * sg, u * sg + v * cg
    # direcao 0 olha para a camera, 4 para a esquerda da tela, 8 de costas
    direita, cima, para = np.array((ca, -sa, 0)), np.array((-sa * sc, -ca * sc, cc)), np.array((sa * cc, ca * cc, sc))
    o = u[..., None] * direita + v[..., None] * cima
    fundo, dono, claro = np.full(u.shape, -np.inf), np.full(u.shape, -9), np.zeros(u.shape)
    for parte, x, y, z, rx, ry, rz in CABECAS[nome]:
        r = np.array((rx, ry, rz))
        p, d = (o - (x, y, z)) / r, para / r
        qa, qb, qc = d @ d, p @ d, (p * p).sum(-1) - 1
        det = qb * qb - qa * qc
        t = np.where(det >= 0, (-qb + np.sqrt(np.maximum(det, 0))) / qa, -np.inf)
        nor = (p + np.where(det >= 0, t, 0)[..., None] * d) / r
        nor /= np.maximum(np.linalg.norm(nor, axis=-1, keepdims=True), 1e-9)
        luz = nor @ (-.45 * direita + .6 * cima + .66 * para)  # da esquerda, de cima e da camera
        vence = t > fundo
        fundo, dono, claro = np.where(vence, t, fundo), np.where(vence, parte, dono), np.where(vence, np.maximum(luz, 0), claro)
    blocos = lambda m: m.reshape(lado, n, lado, n).swapaxes(1, 2).reshape(lado, lado, n * n)
    dono, claro, out = blocos(dono), blocos(claro), {}
    for y, x in zip(*np.nonzero((dono > -9).sum(-1) >= n * n * .45)):
        ali = dono[y, x]
        quantos = {parte: int((ali == parte).sum()) for parte in (OLHO, METAL, PELE, CABELO)}
        parte = max(quantos, key=quantos.get)
        if parte == OLHO:
            c = 4 + 12 * PELE + 11
        else:
            luz = claro[y, x][ali == parte].mean()
            tom = round(9.5 - 8 * luz) if parte != METAL else round(4 - 4 * luz)
            c = 4 + 12 * parte + min(11, max(0, tom + int((ali > -9).sum() < n * n * .8)))
        out[int(x) - lim, int(y) - lim] = c
    return out


def folha(saida, jogo):
    from PIL import Image, ImageDraw
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import gerar_aparencias as g
    pal = g.tinge([(0, 0, 0)] * 256, g.degrades(g.Fonte(jogo)))
    z, w = 6, 36
    o = Image.new("RGB", (w * z * 9 + 110, w * z * len(CABECAS)), (70, 80, 70))
    for i, nome in enumerate(CABECAS):
        ImageDraw.Draw(o).text((4, w * z * i + 90), nome, fill="yellow")
        for d in range(9):
            t = Image.new("RGB", (w, w), (70, 80, 70))
            for (x, y), c in desenho(nome, d, 6).items():
                if 0 <= x + w // 2 < w and 0 <= y + w // 2 < w:
                    t.putpixel((x + w // 2, y + w // 2), tuple(pal[c][:3]))
            o.paste(t.resize((w * z, w * z), 0), (110 + d * w * z, i * w * z))
    o.save(saida)


if __name__ == "__main__":
    folha(Path(sys.argv[2]), Path(sys.argv[3]))
