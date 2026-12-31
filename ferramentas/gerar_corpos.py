#!/usr/bin/env python3
"""gerar_corpos.py - P119, P134, P143, P144: corpo proprio para cada raca e sexo, com armas, escudo e elmo na escala dela.

O corpo nasce de um corpo do proprio jogo (todos os movimentos dele), na escala da raca, com a cabeca de cabecas.py pregada onde o ELMO do jogo diz que a cabeca esta.
As armas sao as do jogo na mesma escala, em volta do ponto do pe. A 3a letra do conjunto (WGS) fica a do jogo: a figura de arma do inventario (WPS*) sai dela.
gerar_corpos.py folha SAIDA.png JOGO [--so gnomo,orc] [--classe B] [--nivel 1]     folha para olhar, nada instalado
gerar_corpos.py figuras SAIDA.png JOGO                                              as figuras do inventario
gerar_corpos.py cortadas JOGO JOGO    depois de instalar: arma que passa da tela da figura e sairia cortada no inventario
gerar_corpos.py montar JOGO JOGO      grava ~/Jogos/_corpos (corpos, armas, figuras e INI); quem instala e o gerar_aparencias.py
"""
import argparse
import math
import shutil
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bam_foto  # noqa: E402
import cabecas  # noqa: E402
import gerar_aparencias as g  # noqa: E402

BAM = 1000
# nome da cabeca: (letra do arquivo, sexo M/F, corpo do jogo, conjunto de armas do jogo, conjunto novo, escala x, escala y, raio da cabeca, figura do jogo)
RACAS = {
    "gnomo": ("G", "M", "CHM", "WQL", "WGS", .76, .66, 5.2, "CDM"),
    "gnoma": ("G", "F", "CHF", "WQN", "WFS", .74, .65, 5.0, "CIF"),
    "meio-orc": ("H", "M", "CHM", "WQL", "WHL", 1.16, 1.06, 5.6, "CHM"),
    "meia-orc": ("H", "F", "CHF", "WQN", "WHN", 1.12, 1.05, 5.3, "CHF"),
    "orc": ("O", "M", "CHM", "WQL", "WOO", 1.22, 1.02, 6.0, "CHM"),
    "orquisa": ("O", "F", "CHF", "WQN", "WOP", 1.18, 1.03, 5.6, "CHF"),
    "goblin": ("B", "M", "CHM", "WQL", "WBB", .72, .62, 5.0, "CIM"),
    "goblina": ("B", "F", "CHF", "WQN", "WEE", .70, .62, 4.8, "CIF"),
    "ogro": ("R", "M", "CHM", "WQL", "WRR", 1.6, 1.35, 7.5, "CHM"),
    "ogra": ("R", "F", "CHF", "WQN", "WRQ", 1.46, 1.24, 6.8, "CHF"),
    "hobgoblin": ("S", "M", "CHM", "WQL", "WII", 1.06, .99, 5.6, "CHM"),
    "hobgoblina": ("S", "F", "CHF", "WQN", "WIY", 1.04, .98, 5.3, "CHF"),
    "kobold": ("K", "M", "CHM", "WQL", "WKK", .60, .52, 4.4, "CIM"),
    "kobolda": ("K", "F", "CHF", "WQN", "WJJ", .58, .52, 4.2, "CIF"),
    "gnoll": ("N", "M", "CHM", "WQL", "WNG", 1.14, 1.16, 5.9, "CHM"),
    "gnolla": ("N", "F", "CHF", "WQN", "WNV", 1.10, 1.14, 5.6, "CHF"),
    "bugbear": ("U", "M", "CHM", "WQL", "WUU", 1.32, 1.13, 6.4, "CHM"),
    "bugbeara": ("U", "F", "CHF", "WQN", "WUT", 1.26, 1.10, 6.1, "CHF"),
    "meio-ogro": ("E", "M", "CHM", "WQL", "WEX", 1.38, 1.20, 6.6, "CHM"),
    "meia-ogra": ("E", "F", "CHF", "WQN", "WEZ", 1.30, 1.14, 6.2, "CHF"),
    "ogro mago": ("M", "M", "CHM", "WQL", "WMA", 1.52, 1.36, 7.2, "CHM"),
    "ogra maga": ("M", "F", "CHF", "WQN", "WMC", 1.42, 1.26, 6.7, "CHF"),
    "pixie": ("P", "M", "CEM", "WQM", "WZD", .56, .52, 3.9, "CEM"),
    "pixie fêmea": ("P", "F", "CEF", "WQM", "WZF", .54, .51, 3.8, "CEF"),
    "homem-lagarto": ("L", "M", "CHM", "WQL", "WZW", 1.12, 1.06, 5.9, "CHM"),
    "mulher-lagarto": ("L", "F", "CHF", "WQN", "WZ1", 1.10, 1.05, 5.6, "CHF"),
    "minotauro": ("T", "M", "CHM", "WQL", "WZ2", 1.40, 1.22, 7.0, "CHM"),
    "minotaura": ("T", "F", "CHF", "WQN", "WZ3", 1.32, 1.18, 6.5, "CHF"),
}
# corpos que cada raca nova precisa: so as classes do Complete Book of Humanoids (docs/racas-jogaveis.json). B serve a guerreiro, clerigo e xama; T ao ladrao; W ao mago
SO = {**dict.fromkeys(("ogro", "ogra", "meio-ogro", "meia-ogra"), "B"), **dict.fromkeys(("ogro mago", "ogra maga"), "BWT"),
      **dict.fromkeys(("orc", "orquisa", "goblin", "goblina", "hobgoblin", "hobgoblina", "kobold", "kobolda", "gnoll", "gnolla", "bugbear", "bugbeara", "pixie", "pixie fêmea"), "BT"),
      "homem-lagarto": "BT", "mulher-lagarto": "BT", "minotauro": "BWT", "minotaura": "BWT"}


@lru_cache(maxsize=64)
def _abre(b):
    return bam_foto.abre(b)


def le_quadros(b):
    """(quadros [(matriz, cx, cy)], ciclos, paleta crua, codigo do RLE)"""
    b = _abre(b)
    nf, _, rle, of, op, _ = struct.unpack_from("<HBBIII", b, 8)
    out = []
    for i in range(nf):
        cx, cy = struct.unpack_from("<hh", b, of + 12 * i + 4)
        (w, h), px, _ = bam_foto.cru(b, i)
        out.append((np.frombuffer(px, np.uint8).reshape(h, w), cx, cy))
    return out, bam_foto.ciclos(b), b[op:op + 1024], rle


def grava_bam(quadros, ciclos, pal):
    """BAM V1"""
    lista = [q for c in ciclos for q in c]
    nf, nc = len(quadros), len(ciclos)
    op = 24 + 12 * nf + 4 * nc
    ol = op + 1024
    pos, ent, dados, cic, p = ol + 2 * len(lista), bytearray(), bytearray(), bytearray(), 0
    for m, cx, cy in quadros:
        h, w = m.shape
        ent += struct.pack("<HHhhI", w, h, cx, cy, (pos + len(dados)) | 0x80000000)  # sem comprimir o quadro: o arquivo inteiro sai apertado
        dados += m.tobytes()
    for c in ciclos:
        cic += struct.pack("<HH", len(c), p)
        p += len(c)
    return b"BAM V1  " + struct.pack("<HBB3I", nf, nc, 0, 24, op, ol) + bytes(ent + cic) + pal + struct.pack(f"<{len(lista)}H", *lista) + bytes(dados)


def escala(m, cx, cy, sx, sy):
    h, w = m.shape
    if w * h <= 1:
        return m, cx, cy
    nw, nh = max(1, round(w * sx)), max(1, round(h * sy))
    xs, ys = np.minimum(w - 1, ((np.arange(nw) + .5) / sx).astype(int)), np.minimum(h - 1, ((np.arange(nh) + .5) / sy).astype(int))
    return m[np.ix_(ys, xs)], round(cx * sx), round(cy * sy)


def lugar_da_cabeca(elmo):
    """(x, y, raio) do elmo em volta do pe, ou None"""
    m, cx, cy = elmo
    y, x = np.nonzero(m > 1)
    if len(x) < 6:
        return None
    return (x.min() + x.max()) / 2 - cx, (y.min() + y.max()) / 2 - cy + 1, max(np.ptp(x), np.ptp(y)) / 2


def prega(nome, corpo, elmo, direcao, sx, sy, raio, giro=None, camera=True):
    """o quadro do corpo na escala nova com a cabeca da raca no lugar da antiga"""
    m, cx, cy = corpo
    if m.size <= 1:
        return corpo
    onde = lugar_da_cabeca(elmo)
    m = m.copy()
    if onde:
        hx, hy, r = onde
        yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
        gente = m > 3
        mx, my = xx[gente].mean() - cx, yy[gente].mean() - cy
        if giro is None:
            ang = math.degrees(math.atan2(hx - mx, my - hy))
            giro = 0 if abs(ang) < 50 else round(ang / 15) * 15
        longe = np.hypot(xx - cx - hx, yy - cy - hy)
        m[(((m >= 40) & (m < 52)) | ((m >= 0x58) & (m < 0x90))) & (longe <= r + 1.5)] = 0
        m[(m >= 76) & (m < 88) & (longe <= 2.2 * r)] = 0  # o cabelo velho comprido sai inteiro
    m, cx, cy = escala(m, cx, cy, sx, sy)
    if not onde:
        return m, cx, cy
    ox, oy = round(hx * sx) + cx, round(hy * sy) + cy
    tem = lambda x, y: 0 <= y + oy < m.shape[0] and 0 <= x + ox < m.shape[1] and m[y + oy, x + ox] > 1  # noqa: E731
    # as asas: de frente e de lado ficam atras do corpo (so onde ele nao esta); de costas, na frente dele
    asas = {p: v for p, v in cabecas.desenho(f"{nome} asas", direcao, raio, -giro).items() if direcao > 4 or not tem(*p)} if nome in cabecas.ASAS else {}
    d = asas | cabecas.desenho(nome, direcao, raio, -giro)
    xs, ys = [x + ox for x, _ in d], [y + oy for _, y in d]
    e, t, w, h = max(0, -min(xs)), max(0, -min(ys)), max(m.shape[1], max(xs) + 1), max(m.shape[0], max(ys) + 1)
    novo = np.zeros((h + t, w + e), np.uint8)
    novo[t:t + m.shape[0], e:e + m.shape[1]] = m
    for (x, y), v in d.items():
        novo[y + oy + t, x + ox + e] = v
    return novo, cx + e, cy + t


def direcoes(ciclos):
    """a direcao (0 a 8) de cada quadro: os ciclos andam de nove em nove"""
    out = {}
    for i, c in enumerate(ciclos):
        for q in c:
            out.setdefault(q, i % 9)
    return out


NADA = (np.zeros((1, 1), np.uint8), 0, 0)  # quadro que nenhum ciclo usa: sem elmo, sem cabeca nova


def par_do_elmo(corpo, elmo):
    """{quadro do corpo: quadro do elmo} pelo ciclo e pela posicao: quatro corpos do jogo tem um quadro a mais que o elmo"""
    out = {}
    for a, b in zip(corpo, elmo, strict=True):
        assert len(a) == len(b)
        for q, e in zip(a, b):
            out.setdefault(q, e)
    return out


def mov_do_elmo(resto):
    return "G1" if resto.startswith("G1") else resto


def corpo_novo(f, nome, letra, nivel, resto):
    """o BAM de um movimento do corpo novo"""
    _, _, base, alt, _, sx, sy, raio, _ = RACAS[nome]
    qs, cic, pal, _ = le_quadros(f.k.pega(f"{base}{letra}{nivel}{resto}", BAM))
    es, ce, _, _ = le_quadros(f.k.pega(f"{alt}H0{mov_do_elmo(resto)}", BAM))
    dirs, elmo = direcoes(cic), par_do_elmo(cic, ce)
    return grava_bam([prega(nome, q, es[elmo[i]] if i in elmo else NADA, dirs.get(i, 0), sx, sy, raio) for i, q in enumerate(qs)], cic, pal)


# a figura do inventario leva o rosto da arte OFICIAL do jogo (ogro, goblin e lobo tem figura propria); a bola 3D so serve ao boneco do mapa, ampliada vira balao
# rosto: (figura de origem, caixa x0 y0 x1 y1 na tela, queixo y, tinta de destino ou None se ja vem nas faixas)
ROSTOS = {"goblin": ("MGO2INV", (44, 33, 81, 55), 53, cabecas.PELE), "ogro": ("MOGRINV", (51, 24, 66, 44), 42, None)}
# focinho: o lobo do jogo, o unico de frente. raca: (tinta do rosto, tinta da juba, meia largura e meia altura do que se aproveita)
FOCINHO = {"kobold": (cabecas.PELE, cabecas.PELE, 9.5, 11), "kobolda": (cabecas.PELE, cabecas.PELE, 9, 10.5), "gnoll": (cabecas.PELE, cabecas.CABELO, 12.5, 14), "gnolla": (cabecas.PELE, cabecas.CABELO, 11.5, 14),
           "bugbear": (cabecas.CABELO, cabecas.CABELO, 13, 14), "bugbeara": (cabecas.CABELO, cabecas.CABELO, 12, 14)}
# raca: (corpo do jogo que serve de base, {classe: classe do desenho}, largura, altura, rosto, escala do rosto, presas, fica com o cabelo, orelhas do goblin)
# P119: cada raca sai de OUTRO desenho do jogo, na estatura dela; trocar so a cabeca deixava oito racas com o mesmo corpo. As largas nascem dos corpos baixos (tronco e maos grandes), crescidos
TROCA, IGUAL = {"F": "C", "C": "F", "T": "C"}, {"F": "F", "C": "C", "T": "T", "W": "W"}
RODA = {"F": "T", "C": "T", "T": "F"}  # leva 18f: com a roupa do humano, 14 figuras do lagarto passavam de 70%; com esta, a maior tem 62%
FIGURAS = {"orc": ("COM", TROCA, 1.06, .98, "ogro", 1.15, 3, False, True), "orquisa": ("COF", TROCA, 1.06, .98, "ogro", 1.0, 2, True, True),
           "goblin": ("CIM", TROCA, .84, .9, "goblin", .92, 0, False, False), "goblina": ("CIF", TROCA, .82, .9, "goblin", .85, 0, True, False),
           "ogro": ("CDM", IGUAL, 1.42, 1.5, "ogro", 1.6, 4, False, False), "ogra": ("CDF", IGUAL, 1.34, 1.4, "ogro", 1.4, 3, True, False),
           "hobgoblin": ("CEM", TROCA, 1.12, 1.07, "goblin", 1.05, 2, False, False), "hobgoblina": ("CEF", TROCA, 1.1, 1.07, "goblin", .95, 2, True, False),
           "kobold": ("CGM", TROCA, .76, .8, "lobo", .85, 0, False, False), "kobolda": ("CGF", TROCA, .74, .8, "lobo", .8, 0, False, False),
           "gnoll": ("CHM", TROCA, 1.0, 1.05, "lobo", 1.1, 0, False, False), "gnolla": ("CHF", TROCA, 1.0, 1.05, "lobo", 1.0, 0, False, False),
           "bugbear": ("CIM", IGUAL, 1.26, 1.4, "lobo", 1.3, 0, False, False), "bugbeara": ("CIF", IGUAL, 1.2, 1.36, "lobo", 1.18, 0, False, False),
           "meio-ogro": ("CDM", TROCA, 1.22, 1.42, "ogro", 1.35, 3, False, False), "meia-ogra": ("CDF", TROCA, 1.18, 1.37, "ogro", 1.2, 2, True, False),
           "ogro mago": ("CGM", IGUAL, 1.36, 1.44, "ogro", 1.5, 4, False, False), "ogra maga": ("CGF", IGUAL, 1.3, 1.4, "ogro", 1.32, 3, True, False),
           "pixie": ("CEM", IGUAL, .74, .76, None, .8, 0, True, False), "pixie fêmea": ("CEF", IGUAL, .72, .75, None, .78, 0, True, False),
           "homem-lagarto": ("CHM", RODA, 1.08, 1.0, "desenho", 1.08, 0, False, False), "mulher-lagarto": ("CHF", RODA, 1.05, .99, "desenho", 1.0, 0, False, False),
           "minotauro": ("COM", IGUAL, 1.24, 1.02, "desenho", 1.22, 0, False, False), "minotaura": ("COF", IGUAL, 1.18, 1.01, "desenho", 1.1, 0, False, False)}
PELUDAS = {"bugbear", "bugbeara"}  # a pele do corpo tambem e pelo
ARMAS_DA_FIGURA = {"CHM": "L", "COM": "L", "CHF": "N", "COF": "N", "CEM": "M", "CEF": "M", "CIM": "HS", "CIF": "HS", "CDM": "S", "CDF": "S", "CGM": "S", "CGF": "S"}  # letra das figuras de arma do jogo
CHIFRES = {"ogro mago": 9, "ogra maga": 7, "kobold": 5, "kobolda": 4}  # altura em pontos na figura
QUEIXO = {"COM": (61, 36), "COF": (60, 35), "CHM": (61, 36), "CHF": (60, 35), "CEM": (61, 42), "CEF": (60, 42), "CGM": (62, 51), "CGF": (60, 51), "CDM": (62, 51), "CDF": (60, 51), "CIM": (62, 51), "CIF": (60, 51)}
TELA_X, TELA_Y, MEIO, CHAO = 60, 60, 62, 154  # folga da tela de trabalho; meio do corpo e sola do pe das figuras altas


def rosto(f, qual):
    """(matriz nas faixas de tinta, meio x, queixo y) do rosto oficial"""
    n, (x0, y0, x1, y1), queixo, parte = ROSTOS[qual]
    b = bam_foto.abre(f.figura(n))
    m, cx, cy = le_quadros(b)[0][0]
    tela = np.zeros((y1 - y0, x1 - x0), np.uint8)
    yy, xx = np.nonzero(m > 3)
    dentro = (yy - cy >= y0) & (yy - cy < y1) & (xx - cx >= x0) & (xx - cx < x1)
    pal = np.array(bam_foto.cru(b, 0)[2], float)
    for y, x in zip(yy[dentro], xx[dentro]):
        v = m[y, x]
        if parte is None:
            v = v if 40 <= v < 52 or v >= 0xB0 else 0
        else:
            r, gr, bl = pal[v]
            if qual == "goblin" and r > gr * 1.12:
                continue  # o arco, a roupa e a sombra sao marrons: nao sao rosto
            v = r * .3 + gr * .6 + bl * .1
            v = 4 + 12 * parte + int(np.clip(10.5 - v / (215 if qual == "goblin" else 190) * 9.5, 0, 11))
        tela[y - cy - y0, x - cx - x0] = v
    for _ in range(2):  # fecha os furos de um ponto com o tom do vizinho
        for y in range(1, tela.shape[0] - 1):
            for x in range(1, tela.shape[1] - 1):
                viz = [int(v) for v in (tela[y - 1, x], tela[y + 1, x], tela[y, x - 1], tela[y, x + 1]) if v]
                if not tela[y, x] and len(viz) >= 3:
                    tela[y, x] = sorted(viz)[-1]
    xs = np.nonzero(tela[queixo - y0 - 10:queixo - y0].any(0))[0]
    return tela, (xs.min() + xs.max()) / 2, queixo - y0


def focinho(f, nome, esc):
    """(matriz ja na escala, meio x, queixo y) da cara do lobo; a escala e nos tons, nao nos pontos, para nao borrar os olhos"""
    dentro, fora, lx, ly = FOCINHO[nome]
    b = bam_foto.abre(f.figura("MWLF0INV"))
    m = le_quadros(b)[0][0][0]
    pal = np.array(bam_foto.cru(b, 0)[2], float)[:, :3]
    luz = (pal @ (.3, .6, .1))[m] * (m > 3)
    luz = luz[:29, :26]
    h, w = luz.shape
    nh, nw = round(h * esc), round(w * esc)
    grande = np.array(Image.fromarray(luz.astype(np.float32)).resize((nw, nh), Image.Resampling.BICUBIC))
    cheio = np.array(Image.fromarray(((m > 3)[:29, :26] * 255).astype(np.uint8)).resize((nw, nh), Image.Resampling.BILINEAR)) > 127
    y, x = (np.mgrid[0:nh, 0:nw] + .5) / esc
    longe = np.hypot((x - 11.5) / lx, (y - 12.5) / ly)
    rosto_ = np.hypot((x - 11) / 6.5, (y - 12.5) / 8.5) <= 1
    baixo, alto = np.percentile(grande[cheio], (4, 97))
    tom = np.clip(10.5 - (grande - baixo) / (alto - baixo) * 10, 0, 11).astype(np.uint8)
    if dentro == cabecas.PELE:  # a pele clara do jogo apaga o desenho: tons mais fundos
        tom = np.where(rosto_ | (fora == dentro), np.clip(tom * .85 + 2.6, 0, 11).astype(np.uint8), tom)
    orelha = (y < 7) & (np.abs(x - 11.5) < 11)
    return np.where(cheio & ((longe <= 1) | orelha), 4 + 12 * np.where(rosto_, dentro, fora) + tom, 0).astype(np.uint8), 11.5 * esc, 21 * esc


def desenhado(nome, esc):
    """(matriz, meio x, queixo y) da cabeca de cabecas.py no tamanho da figura: contorno, escama no lagarto e pelo no touro, para nao virar balao (P318: o jogo nao tem figura dessas racas)"""
    raio = 10 * esc
    d = cabecas.desenho(f"{nome} figura", 2 if "lagarto" in nome else 0, raio, camera=.16)  # de frente o focinho do lagarto some
    x0, y0 = min(x for x, _ in d), min(y for _, y in d)
    m = np.zeros((max(y for _, y in d) - y0 + 1, max(x for x, _ in d) - x0 + 1), np.uint8)
    for (x, y), c in d.items():
        escuro = 0
        if (c - 4) // 12 != cabecas.METAL and (c - 4) % 12 < 10:
            escuro = ((x + 2 * (y % 4 // 2)) % 4 == 0 or y % 4 == 0 and (x + y) % 2 == 0) if "lagarto" in nome else (x * 7 + y // 3 * 5) % 6 == 0
        borda = any((x + i, y + j) not in d for i, j in ((1, 0), (-1, 0), (0, 1)))
        m[y - y0, x - x0] = c - (c - 4) % 12 + min(11, (c - 4) % 12 + int(escuro) + 3 * borda)
    return m, -x0, round(raio * 1.0) - y0


def asas_e_antenas(novo, nome, x, queixo, esc):
    """a pixie fica com o rosto do jogo; as asas entram atras do corpo e as antenas saem do cabelo"""
    raio, ombro = 10 * esc, queixo + round(4 * esc)
    yy, xx = np.mgrid[0:novo.shape[0], 0:novo.shape[1]]
    for lado in (-1, 1):
        for graus, longo, largo in ((42, 38 * esc, 10.5 * esc), (-28, 30 * esc, 8 * esc)):  # a asa de cima fica na frente da de baixo
            s, c = math.sin(math.radians(graus)), math.cos(math.radians(graus))
            u = ((xx - x) * lado * c - (yy - ombro) * s) / longo   # 0 na raiz, 1 na ponta
            v = ((xx - x) * lado * s + (yy - ombro) * c) / largo
            meia = np.sqrt(np.clip(u, 0, 1)) * np.sqrt(np.clip(1 - u ** 3, 0, 1))  # estreita na raiz, larga e redonda na ponta
            dentro = (u > 0) & (u < 1) & (np.abs(v) < meia)
            borda = dentro & ~(np.roll(dentro, 1, 0) & np.roll(dentro, -1, 0) & np.roll(dentro, 1, 1) & np.roll(dentro, -1, 1))
            nervo = np.min([np.abs(v - k * np.clip(u, 0, 1)) * largo for k in (-.55, 0, .55)], 0) < .5
            tom = np.where(borda, 8, np.where(nervo, 5, np.clip(np.round(1 + 2.5 * (1 - u)), 0, 11))).astype(int)
            novo[dentro & (novo < 4)] = (4 + tom)[dentro & (novo < 4)]
    for lado in (-1, 1):
        x0 = x + lado * round(3.5 * esc)
        cheio = np.nonzero(novo[:queixo, x0] > 3)[0]
        topo = int(cheio[0]) - 1 if len(cheio) else queixo - round(2 * raio)
        for k in range(8):
            novo[topo - k, x0 + lado * (k * k // 14)] = 4 + 12 * cabecas.CABELO + 7
        novo[topo - 9:topo - 7, x0 + lado * 3:x0 + lado * 3 + 2] = 5


def mesa(qs, n0=0, n1=1):
    """os dois pedacos da figura (o de baixo desenhado 80 pontos abaixo) numa tela so; o ponto (0, 0) dela fica em (TELA_X, TELA_Y)"""
    t = np.zeros((320, 320), np.uint8)
    for i, n in enumerate((n0, n1)):
        m, cx, cy = qs[n]
        z = t[TELA_Y - cy + 80 * i:, TELA_X - cx:][:m.shape[0], :m.shape[1]]
        z[m > 0] = m[m > 0]
    return t


def desmonta(t):
    """a tela de volta em dois quadros"""
    out = []
    for i, p in enumerate((t[:TELA_Y + 80], t[TELA_Y + 80:])):
        y, x = np.nonzero(p)
        if len(y):
            y0, x0 = y.min(), x.min()
            out.append((p[y0:y.max() + 1, x0:x.max() + 1].copy(), int(TELA_X - x0), int((TELA_Y if i == 0 else 0) - y0)))
        else:
            out.append((np.zeros((1, 1), np.uint8), 0, 0))
    return out


def _dobra(m):
    """Scale2x: dobra o desenho sem serrilhar as diagonais e sem inventar cor"""
    p = np.pad(m, 1)
    b, d, e, r = p[:-2, 1:-1], p[1:-1, :-2], p[1:-1, 2:], p[2:, 1:-1]  # cima, esquerda, direita, baixo
    o = np.repeat(np.repeat(m, 2, 0), 2, 1)
    livre = (b != r) & (d != e)
    for (i, j), v, c in (((0, 0), b, d), ((0, 1), b, e), ((1, 0), r, d), ((1, 1), r, e)):
        o[i::2, j::2] = np.where(livre & (v == c), v, m)
    return o


def estica(t, sx, sy, chao, meio):
    """a tela com o desenho em outra escala: `meio` e `chao` sao (de, para). Cada ponto novo leva a tinta que mais aparece debaixo dele e o tom do meio dela"""
    g4 = _dobra(_dobra(t))
    o = np.zeros_like(t)
    ys, xs = np.nonzero(t)
    if not len(ys):
        return o
    fy, fx = lambda v: (v - TELA_Y - chao[0]) * sy + chao[1] + TELA_Y, lambda v: (v - TELA_X - meio[0]) * sx + meio[1] + TELA_X
    for y in range(max(0, int(fy(ys.min())) - 1), min(o.shape[0], int(fy(ys.max() + 1)) + 2)):
        a, b = ((y + k - chao[1] - TELA_Y) / sy + chao[0] + TELA_Y for k in (0, 1))
        for x in range(max(0, int(fx(xs.min())) - 1), min(o.shape[1], int(fx(xs.max() + 1)) + 2)):
            c, d = ((x + k - meio[1] - TELA_X) / sx + meio[0] + TELA_X for k in (0, 1))
            q = g4[round(a * 4):max(round(b * 4), round(a * 4) + 1), round(c * 4):max(round(d * 4), round(c * 4) + 1)].ravel()
            if q.size == 0 or np.count_nonzero(q) * 2 < q.size:
                continue
            q = np.sort(q[q > 0])
            tinta = np.where(q < 4, 0, np.where(q < 88, 1 + (q.astype(int) - 4) // 12, 100 + q.astype(int) // 16))
            v, n = np.unique(tinta, return_counts=True)
            q = q[tinta == v[n.argmax()]]
            o[y, x] = q[len(q) // 2]
    return o


def ajuste(nome):
    """(sx, sy, (chao de, para), (meio de, para)) da figura da raca: o mesmo vale para as armas dela"""
    base, _, sx, sy = FIGURAS[nome][:4]
    de = {"C": 131, "E": 148}[{"D": "C", "I": "C", "G": "C"}.get(base[1], base[1])] if base[1] not in "HO" else CHAO
    return sx, sy, (de, de if sy < 1 and base[1] not in "HO" else CHAO), (QUEIXO[base][0], MEIO)


def arma_na_tela(t, nome, mao):
    """a arma na escala da raca, com o cabo parado na mao; do lado em que ela passaria da tela que o motor pinta, cresce menos no comprimento e a ponta aparece. A que cabe sai igual"""
    import bonecos_gigantes as bg
    sx, sy, chao, meio = ajuste(nome)
    nova = estica(t, sx, sy, chao, meio)
    p = bg.mao.pontos((nova, TELA_X, TELA_Y), 1)
    la = np.array([(mao[0] - meio[0]) * sx + meio[1], (mao[1] - chao[0]) * sy + chao[1]])  # a mao na figura da raca
    ex, ey = bg.cabe(p, la, 1, .5) if len(p) else ((1, 1), (1, 1))
    if min(*ex, *ey) == 1:
        return nova
    m, cx, cy = bg.amplia((t, TELA_X, TELA_Y), mao, (tuple(sx * e for e in ex), tuple(sy * e for e in ey)), 0)
    x0, y0 = (int(round(v)) for v in (TELA_X - cx + la[0] - mao[0], TELA_Y - cy + la[1] - mao[1]))
    o, (h, w) = np.zeros_like(t), m.shape
    a, b, c, d = max(0, y0), min(o.shape[0], y0 + h), max(0, x0), min(o.shape[1], x0 + w)
    o[a:b, c:d] = m[a - y0:b - y0, c - x0:d - x0]
    return o


def arma_da_figura(f, nome, resto):
    """a figura de uma arma, escudo ou elmo no tamanho da raca, em volta do mesmo ponto do corpo: a mao nao sai do cabo"""
    acha = lambda q: next(n for x in ARMAS_DA_FIGURA[FIGURAS[nome][0]] if f.tem(n := f"WP{x}{q}INV", BAM))  # noqa: E731
    qs, _, pal, _ = le_quadros(f.k.pega(acha(resto), BAM))
    import bonecos_gigantes as bg  # aqui dentro: ele usa este arquivo
    if bg.assenta_no_corpo(resto):  # escudo e elmo: encolher tiraria do lugar; na raca grande o alto do elmo fica fora da tela
        t = estica(mesa(qs), *ajuste(nome))
    else:
        t = arma_na_tela(mesa(qs), nome, bg.mao_da_figura(*le_quadros(f.k.pega(acha("CL"), BAM))[:2]))
    return grava_bam(desmonta(t), [[0, 0, 1, 1]], pal)


def forra(t, buraco):
    """fecha o buraco que a barba deixa no peito: a tinta de roupa que mais encosta nele, com o tom correndo de uma borda a outra e o vinco do peito"""
    ys, xs = np.nonzero(buraco)
    if not len(ys):
        return t
    perto = np.zeros_like(buraco)
    for i, j in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2)):
        perto |= np.roll(buraco, (i, j), (0, 1))
    borda = perto & ~buraco & (t >= 4) & (t < 88)
    tinta = np.bincount((t[borda].astype(int) - 4) // 12).argmax() if borda.any() else cabecas.PELE
    sim = borda & ((t.astype(int) - 4) // 12 == tinta)
    tom = np.where(sim, (t.astype(int) - 4) % 12, 0).astype(float)
    tom[buraco] = tom[sim].mean() if sim.any() else 5
    vale = (buraco | sim).astype(float)
    for _ in range(300):  # o tom assenta como calor: liso, sem faixas
        soma = sum(np.roll(tom * vale, d, e) for d, e in ((1, 0), (-1, 0), (1, 1), (-1, 1)))
        n = sum(np.roll(vale, d, e) for d, e in ((1, 0), (-1, 0), (1, 1), (-1, 1)))
        tom[buraco] = (soma / np.maximum(n, 1))[buraco]
    meio, lx, alto, ly = xs.mean(), max(1, np.ptp(xs) / 2), ys.min(), max(1, np.ptp(ys))
    u, v = (np.arange(t.shape[1]) - meio) / lx, ((np.arange(t.shape[0]) - alto) / ly)[:, None]
    vinco = 1.8 * np.exp(-(u * 5) ** 2) + 1.6 * np.exp(-((v - .55 - .12 * u ** 2) * 9) ** 2) - 1.2 * np.exp(-((np.abs(u) - .45) * 3) ** 2 - ((v - .3) * 4) ** 2)
    t[buraco] = (4 + 12 * tinta + np.clip(np.round(tom + vinco), 0, 11))[buraco]
    return t


def tira_cabeca(t, hx, queixo, capuz, cabelo):
    """(tela sem o rosto, o cabelo e a barba, meio do rosto, o cabelo que fica)"""
    yy, xx = np.mgrid[0:t.shape[0], 0:t.shape[1]]
    x, y = xx - TELA_X, yy - TELA_Y
    pele, pelos = (t >= 40) & (t < 52), (t >= 76) & (t < 88) & (y < 80)
    ali = pele & (y <= queixo + 2) & (np.abs(x - hx) <= 12)
    if ali.any():
        hx = round(x[ali].mean())
    fica = t * (pelos & cabelo & (y <= queixo + 14)).astype(np.uint8)
    barba = pelos & (y > queixo) & (np.abs(x - hx) <= 14)
    t = t.copy()
    t[ali | (pelos & (y <= queixo + 14)) | ((t < 4) & (y <= queixo))] = 0  # a sombra da cabeca velha sai com ela
    t[barba] = 0
    return forra(t, barba), hx, fica


def figura(f, nome, letra, nivel):
    """o BAM da figura do inventario; gnomo e meio-orc ja tem a deles no jogo (CGM*, COM*) e ficam com ela"""
    base, classes, _, _, qual, esc, presas, cabelo, orelhas = FIGURAS[nome]
    letra = classes.get(letra, letra)
    qs, _, pal, _ = le_quadros(f.figura(f"{base}{letra}{nivel}INV"))
    hx, queixo = QUEIXO[base]
    capuz = letra == "T"
    sx, sy, chao, meio = ajuste(nome)
    if qual is None:  # a pixie
        novo = estica(mesa(qs), sx, sy, chao, meio)
        asas_e_antenas(novo, nome, TELA_X + round((hx - meio[0]) * sx + meio[1]), TELA_Y + round((queixo - chao[0]) * sy + chao[1]), esc)
        return grava_bam(desmonta(novo), [[0, 0, 1, 1]], pal)
    t, hx, longo = tira_cabeca(mesa(qs), hx, queixo, capuz, cabelo)
    if nome in PELUDAS:
        t = np.where((t >= 40) & (t < 52), t + 36, t).astype(np.uint8)
    novo, longo = estica(t, sx, sy, chao, meio), estica(longo, sx, sy, chao, meio)
    hx, queixo = round((hx - meio[0]) * sx + meio[1]), round((queixo - chao[0]) * sy + chao[1]) + (2 if capuz else 0)
    r, rx, ry = focinho(f, nome, esc) if qual == "lobo" else desenhado(nome, esc) if qual == "desenho" else rosto(f, qual)
    camada = []  # (matriz, meio, queixo, escala)
    if orelhas:
        o, ox, oy = rosto(f, "goblin")
        o = o.copy()
        o[:, int(ox) - 7:int(ox) + 8] = 0
        o[int(oy) - 8:] = 0
        camada.append((o, ox, oy, .85))
    camada.append((r, rx, ry, 1 if qual in ("lobo", "desenho") else esc))
    X, Y = TELA_X, TELA_Y
    for q, qx, qy, s in camada:
        q, _, _ = escala(q, 0, 0, s, s)
        for a, b in zip(*np.nonzero(q)):
            i, k = Y + queixo - round(qy * s) + a, X + hx - round(qx * s) + b
            if 0 <= i < novo.shape[0] and 0 <= k < novo.shape[1] and not (capuz and novo[i, k] > 3 and a < q.shape[0] * .25):
                novo[i, k] = q[a, b]
    boca = Y + queixo - round(5 * esc)
    for k in range(presas):
        for lado in (-1, 1):
            novo[boca - k, X + hx + lado * round(3 * esc)] = 4 + min(3, k)
    novo[longo > 0] = longo[longo > 0]
    if nome == "orc":
        for k in range(7):
            novo[Y + queixo - round(18 * esc) - 3 + abs(k - 3) // 2:Y + queixo - round(18 * esc) + 3, X + hx - 1 + k // 3] = 76 + 3 + k
    for lado in (-1, 1) if nome in CHIFRES else ():
        n, x0 = CHIFRES[nome] + 2, X + hx + lado * round(4 * esc)
        topo = int(np.nonzero(novo[:, x0] > 3)[0][0]) + 2  # nasce dentro do cabelo
        for k in range(n):
            xc, grosso = x0 + lado * round(3 * math.sin(k / (n - 1) * 2.4)), 1 + round(2 * (1 - k / (n - 1)))
            for d in range(grosso):
                novo[topo - k, xc + d - grosso // 2] = 4 + min(11, 1 + 2 * d + (4 if k < 2 else 0))
    for x in range(X + hx - 6, X + hx + 7):  # o vao entre o queixo e a gola vira pescoco
        cheio = np.nonzero(novo[Y + queixo - 5:Y + queixo + 10, x] > 3)[0] + Y + queixo - 5
        for a, b in zip(cheio, cheio[1:]):
            novo[a + 1:b, x] = 4 + 12 * (cabecas.CABELO if nome in PELUDAS else cabecas.PELE) + 8
    cheio = np.pad(novo > 0, 1)
    novo[sum(np.roll(cheio, (i, j), (0, 1)).astype(int) for i in (-1, 0, 1) for j in (-1, 0, 1))[1:-1, 1:-1] < 3] = 0  # ponto solto (ha um no CIFC4 do jogo)
    return grava_bam(desmonta(novo), [[0, 0, 1, 1]], pal)


PELE_DA_FOLHA = {"lagarto": 53, "minotauro": 8, "minotaura": 8}  # so na folha para olhar: a pele de verdade e a que a pessoa escolhe


def folha_figuras(saida, jogo, so):
    f = g.Fonte(jogo)
    graus = g.degrades(f)
    colunas = [("F", 1), ("F", 4), ("W", 2), ("T", 1)]
    nomes = [("gnomo", "CGM"), ("gnoma", "CGF"), ("meio-orc", "COM"), ("meia-orc", "COF"), *((n, None) for n in FIGURAS)]
    nomes = [x for x in nomes if x[0] in so]
    z, w, h = 2, 130, 165
    o = Image.new("RGB", (w * z * 4 * 3, h * z * math.ceil(len(nomes) / 3)))
    for i, (nome, pronta) in enumerate(nomes):
        for j, (letra, nivel) in enumerate(colunas):
            b = f.figura(f"{pronta}{letra}{nivel}INV") if pronta else figura(f, nome, letra, nivel)
            tela = np.full((h, w, 3), (70, 80, 70), np.uint8)
            tons = list(graus)
            tons[g.CORES[3]] = graus[PELE_DA_FOLHA.get(nome.split("-")[-1], g.CORES[3])]
            pal = g.tinge([(0, 0, 0)] * 256, tons)
            for k, q in enumerate(le_quadros(b)[0][:2]):
                poe(tela, q, pal, 0, 80 * k)
            x, y = (i % 3) * 4 + j, i // 3
            o.paste(Image.fromarray(tela).resize((w * z, h * z), 0), (x * w * z, y * h * z))
            ImageDraw.Draw(o).text((x * w * z + 4, y * h * z + 4), f"{nome} {letra}{nivel}", fill="yellow")
    o.save(saida)


def pinta(m, pal):
    im = np.array([(70, 80, 70) if v == 0 else (45, 50, 45) if v < 4 else pal[v][:3] for v in range(256)], np.uint8)
    return im[m]


def poe(tela, q, pal, x, y):
    m, cx, cy = q
    cor = pinta(m, pal)
    for j in range(m.shape[0]):
        for i in range(m.shape[1]):
            a, b = y + j - cy, x + i - cx
            if m[j, i] and 0 <= a < tela.shape[0] and 0 <= b < tela.shape[1]:
                tela[a, b] = cor[j, i]


def folha(saida, jogo, nomes, letra, nivel):
    f = g.Fonte(jogo)
    pal = g.tinge([(0, 0, 0)] * 256, g.degrades(f))
    z, w, h = 3, 110, 120
    movs = (("G11", 0, 3), ("A1", 0, 6), ("A3", 0, 8), ("CA", 0, 4), ("G15", 45, -1))
    o = Image.new("RGB", (w * z * 6, h * z * len(nomes)))
    for li, nome in enumerate(nomes):
        _, _, base, alt, _, sx, sy, raio, _ = RACAS[nome]
        for co, (mov, ciclo, n) in enumerate(((m, c + d, n) for (m, c, n), d in zip((movs[0], movs[0], movs[1], movs[2], movs[3], movs[4]), (1, 7, 2, 4, 0, 3)))):
            qs, cic, _, _ = le_quadros(f.k.pega(f"{base}{letra}{nivel}{mov}", BAM))
            es = le_quadros(f.k.pega(f"{alt}H0{mov_do_elmo(mov)}", BAM))[0]
            q = cic[ciclo][n]
            tela = np.full((h, w, 3), (70, 80, 70), np.uint8)
            poe(tela, prega(nome, qs[q], es[q], ciclo % 9, sx, sy, raio), pal, 55, 98)
            o.paste(Image.fromarray(tela).resize((w * z, h * z), 0), (co * w * z, li * h * z))
        ImageDraw.Draw(o).text((4, li * h * z + 4), f"{nome} {letra}{nivel}", fill="yellow")
    o.save(saida)
    print(saida, o.size)


SAIDA = g.CORPOS  # EET_GERADOS troca a pasta
CLASSES = (("B", "C", 0x60), ("B", "F", 0x61), ("W", "W", 0x62), ("T", "T", 0x63))  # corpo, figura, primeiro par do numero
JA_TEM = {"gnomo": 4, "gnoma": 0x14, "meio-orc": 5, "meia-orc": 0x15}  # numeros do proprio jogo: passam a usar o corpo novo
NOVAS = {"orc": 0xC0, "orquisa": 0xC1, "goblin": 0xC2, "goblina": 0xC3, "ogro": 0xC4, "ogra": 0xC5, "hobgoblin": 0xC6, "hobgoblina": 0xC7, "kobold": 0xC8, "kobolda": 0xC9, "gnoll": 0xCA, "gnolla": 0xCB,
         "bugbear": 0xCC, "bugbeara": 0xCD, "meio-ogro": 0xCE, "meia-ogra": 0xCF, "ogro mago": 0xD0, "ogra maga": 0xD1,
         "pixie": 0xD2, "pixie fêmea": 0xD3, "homem-lagarto": 0xD4, "mulher-lagarto": 0xD5, "minotauro": 0xD6, "minotaura": 0xD7}
# a lobisomem femea nasce do lobisomem do jogo (garra, cauda, postura de bicho): mais esguia e de pelo cinza-claro. Corpo de gente com cabeca de lobo parecia fantasia (24/12/2026)
# 0x7E02 a 0x7E04 o motor nao desenha (so o circulo); 0x7E10 e 0x7E20 sim (foto de 24/12)
LOBAS = {0x7E10: (0x7E00, "MWER", "ZWER"), 0x7E20: (0x7E01, "MGWE", "ZGWE")}
ESGUIA = (.84, .95)


def corpo_de(nome, letra):
    return f"Z{RACAS[nome][0]}{RACAS[nome][1]}{letra}"


def inis(f):
    """{numero: texto do INI}"""
    out = {}
    for nome, r in RACAS.items():
        for letra, fig, alto in CLASSES:
            if letra not in SO.get(nome, "BWT"):
                continue
            num = alto * 256 + (JA_TEM.get(nome) or NOVAS[nome])
            molde = f.ini(alto * 256 + 0x10 * (r[1] == "F"))
            figura_ = f"{FIGURAS[nome][0] if nome in JA_TEM else corpo_de(nome, letra)[:3]}{fig}" if nome not in JA_TEM else g.valor(f.ini(num), "resref_paperdoll")
            t = g.troca(molde, resref=corpo_de(nome, letra), resref_paperdoll=figura_, height_code=r[4], height_code_helmet=r[4], armor_max_code=4)
            out[num] = f"// {nome} (univo_aparencia)\n" + t.split("\n", 1)[1]
            if nome in JA_TEM and alto == 0x60 and f.ini(0x6500 + JA_TEM[nome]):  # o monge usa o corpo do clerigo
                out[0x6500 + JA_TEM[nome]] = out[num]
    for num, (molde, de, para) in LOBAS.items():
        t = f.ini(molde)
        out[num] = g.troca(t, resref=para)
    return out


def tarefas(f):
    """[(nome do arquivo, como fazer)]"""
    bams = {n for n, t in f.k.r if t == BAM} | {n[:-4] for n in f.k.ov if n.endswith(".BAM")}
    out = []
    for nome, r in RACAS.items():
        for letra in SO.get(nome, "BWT"):
            for nivel in "1234":
                for x in "CF" if letra + nivel == "B4" else letra:  # a armadura completa tem desenho por classe (resref_armor_specific): CHMC4 e CHMF4; CHMB4 nao existe
                    de = f"{r[2]}{x}{nivel}"
                    out += [(corpo_de(nome, x) + n[4:], ("corpo", nome, x, nivel, n[5:])) for n in sorted(bams) if n.startswith(de) and not n.endswith("INV")]
        for letra in () if nome in JA_TEM else [x for x in "CFWT" if {"C": "B", "F": "B"}.get(x, x) in SO[nome]]:
            out += [(f"Z{r[0]}{r[1]}{letra}{nivel}INV", ("figura", nome, letra, nivel)) for nivel in "1234"]
        out += [(r[4] + n[3:], ("arma", nome, n)) for n in sorted(bams) if n.startswith(r[3]) and not n.endswith("INV")]
        if nome not in JA_TEM:  # figuras de arma, escudo e elmo na escala da raca, pela letra propria dela (a 3a do conjunto)
            letra = ARMAS_DA_FIGURA[FIGURAS[nome][0]][-1]
            out += [(f"WP{r[4][2]}{n[3:]}", ("arma_da_figura", nome, n[3:-3])) for n in sorted(bams) if n.startswith("WP" + letra) and n.endswith("INV")]
    for _, de, para in LOBAS.values():
        out += [(para + n[4:], ("loba", n)) for n in sorted(bams) if n.startswith(de)]
    nossos = g.nossos(f.k.j)
    # as armas dos gigantes, o chapeu e o martelo de duas maos (univo_eet) ja vem prontos para as racas antigas: ficam os dele
    dele = {p.stem.upper() for d in ("gigantes", "chapeu", "martelo2m") for p in Path(f.k.j).glob(f"univo_eet/{d}/*")} - nossos if f.k.j else set()
    out = [x for x in out if x[0] not in dele or x[0] not in bams]
    usados = [n for n, _ in out if n in bams and n not in nossos]
    # instalado, os nomes do jogo sao os nossos; fora disso, nome repetido estragaria um arquivo dele
    assert len({n for n, _ in out}) == len(out) and (not usados or g.instalado(f.k.j)), usados[:5]
    return out


_F = None


def passa_da_tela(b):
    """quantos pontos da figura ficam fora da tela que o motor pinta: (esquerda, direita, cima, baixo)"""
    import bonecos_gigantes as bg
    qs, cic, _, _ = le_quadros(b)
    p = bg.mao.pontos((mesa([qs[cic[0][0]], qs[cic[0][2]]]), TELA_X, TELA_Y), 1)
    larg, alt = bg.TELA_DO_BONECO
    return tuple(int(max(0, v)) for v in (-p[:, 0].min(), p[:, 0].max() - larg + 1, -p[:, 1].min(), p[:, 1].max() - alt + 1)) if len(p) else (0,) * 4


def cortadas(jogo, folga=4):
    """le as figuras INSTALADAS das racas novas; saida 1 se alguma arma passar da tela mais do que `folga` pontos. Escudo e elmo so se contam: o alto do elmo na raca grande e limite aceito"""
    import bonecos_gigantes as bg
    f = g.Fonte(jogo, corpos=False)
    ruins, pouco, corpo = [], 0, 0
    for nome, (como, *_) in tarefas(f):
        if como == "arma_da_figura" and any(z := passa_da_tela(f.k.pega(nome, BAM))):
            if bg.assenta_no_corpo(nome[3:-3]):
                corpo += 1
            elif max(z) > folga:
                ruins.append(f"{nome}: fora da tela {z} (esquerda, direita, cima, baixo)")
            else:
                pouco += 1
    print(f"armas cortadas na figura: {len(ruins)}; {pouco} com ate {folga} pontos fora; {corpo} escudos e elmos passam (limite aceito)")
    print(*ruins[:20], sep="\n")
    return int(bool(ruins))


def _abre_fonte(jogo):
    global _F
    _F = g.Fonte(jogo, corpos=False)


def pelo_claro(pal):
    """a mesma paleta com o pelo marrom virado cinza-claro; os olhos vermelhos ficam"""
    out = bytearray(pal)
    for i in range(2, 256):
        b, gr, r = pal[4 * i:4 * i + 3]
        if r > 110 and gr < r * .4:
            continue
        luz = min(255, (.45 * r + .4 * gr + .15 * b) * 1.45 + 6)
        out[4 * i:4 * i + 3] = bytes(int(min(255, .75 * luz * k + .25 * v)) for k, v in zip((1.0, .99, 1.02), (b, gr, r)))
    return bytes(out)


def loba(f, n):
    """a animacao do lobisomem do jogo em femea"""
    qs, cic, pal, _ = le_quadros(f.k.pega(n, BAM))
    qs = [q if n.endswith("INV") and i and q[0].size < 50 else escala(*q, *ESGUIA) for i, q in enumerate(qs)]
    return grava_bam(qs, cic, pelo_claro(pal))


def _faz(x):
    nome, (como, *resto) = x
    if como == "arma":
        raca, n = resto
        qs, cic, pal, _ = le_quadros(_F.k.pega(n, BAM))
        b = grava_bam([escala(*q, RACAS[raca][5], RACAS[raca][6]) for q in qs], cic, pal)
    else:
        b = {"corpo": corpo_novo, "figura": figura, "arma_da_figura": arma_da_figura, "loba": loba}[como](_F, *resto)
    (SAIDA / "bam" / f"{nome}.bam").write_bytes(g.aperta(b))


def montar(jogo, processos=8):
    f = g.Fonte(jogo, corpos=False)
    feito = tarefas(f)
    shutil.rmtree(SAIDA, ignore_errors=True)
    (SAIDA / "bam").mkdir(parents=True)
    (SAIDA / "ini").mkdir()
    for n, t in inis(f).items():
        (SAIDA / "ini" / f"{n:04X}.INI").write_text(t, encoding="latin1")
    with ProcessPoolExecutor(processos, initializer=_abre_fonte, initargs=(jogo,)) as fila:
        for _ in fila.map(_faz, feito, chunksize=8):
            pass
    print(f"{SAIDA}: {len(feito)} animacoes, {sum(p.stat().st_size for p in (SAIDA / 'bam').iterdir()) // 2**20} MB")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("folha", "figuras", "montar", "cortadas"))
    p.add_argument("saida", type=Path, help="a imagem; em montar, repita a pasta do jogo")
    p.add_argument("jogo", type=Path)
    p.add_argument("--so", default=",".join(RACAS))
    p.add_argument("--classe", default="B")
    p.add_argument("--nivel", default="1")
    a = p.parse_args(argv)
    if a.acao == "cortadas":
        return cortadas(a.jogo)
    if a.acao == "montar":
        montar(a.jogo)
        return 0
    if a.acao == "figuras":
        folha_figuras(a.saida, a.jogo, a.so.split(","))
        return 0
    folha(a.saida, a.jogo, a.so.split(","), a.classe, a.nivel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
