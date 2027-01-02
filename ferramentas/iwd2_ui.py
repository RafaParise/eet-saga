#!/usr/bin/env python3
"""Monta e instala o mod iwd2_ui, a interface do Icewind Dale 2 na saga (P83).

iwd2_ui.py montar                     gera o mod completo em ~/Jogos/_mod-iwd2_ui (arte tirada do Icewind Dale 2 do Rafael)
iwd2_ui.py instalar JOGO [--aplicar] [--rapido]  monta e instala; reinstala se ja houver. Sem --aplicar so diz o que faria
iwd2_ui.py tirar JOGO [--aplicar]     desinstala: volta a interface de antes
iwd2_ui.py conferir JOGO              0 = instalado, menus iguais aos do projeto e toda arte citada existe

A tela do IWD2 (800x600) entra a 1,28: 1024x768, a altura exata do espaco de menus do jogo.
A versao final (~/Jogos/EET-iwd/eet) e recusada sem --final: ela so muda com o Rafael.
"""
import argparse
import re
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

import pele_iwd2
import telas_iwd2 as t

FONTE = t.RAIZ / "mods" / "iwd2_ui"
MOD = Path.home() / "Jogos" / "_mod-iwd2_ui" / "iwd2_ui"
FINAL = Path.home() / "Jogos" / "EET-iwd" / "eet"
S = 1.28
TP2 = "iwd2_ui/iwd2_ui.tp2"


def esc(v):
    return round(v * S)


def ampliar(im, w=None, h=None):
    """Amplia sem franja: a cor do transparente nao vaza para a borda."""
    tam = (w or max(1, esc(im.width)), h or max(1, esc(im.height)))
    r, g, b, a = im.split()
    pre = [Image.composite(c, Image.new("L", im.size), a) for c in (r, g, b)]
    pre = [c.resize(tam, Image.LANCZOS) for c in pre]
    a2 = a.resize(tam, Image.LANCZOS)
    saida = Image.merge("RGBA", (*pre, a2.point(lambda v: 255 if v >= 128 else 0)))
    return saida


def indexar(im, cores):
    """(paleta BGRA de 256, pixels). Indice 0 = transparente."""
    a = im.getchannel("A")
    q = im.convert("RGB").quantize(cores, dither=Image.Dither.NONE)
    p = (q.getpalette() or [])[:cores * 3]
    p += [0] * (cores * 3 - len(p))
    # verde puro e a cor transparente do motor: a arte nunca pode cair nela por acaso
    cs = [bytes((p[i + 2], p[i + 1], p[i], 0)) for i in range(0, len(p), 3)]
    pal = b"\0\xff\0\0" + b"".join(b"\0\xfe\0\0" if c == b"\0\xff\0\0" else c for c in cs)
    pal += bytes(1024 - len(pal))
    px = bytes(0 if not o else v + 1 for v, o in zip(q.tobytes(), a.tobytes()))
    return pal, px


def gravar_mos(im):
    c, l = -(-im.width // 64), -(-im.height // 64)
    pals, desl, dados = [], [], b""
    for y in range(l):
        for x in range(c):
            pal, px = indexar(im.crop((x * 64, y * 64, min(im.width, x * 64 + 64), min(im.height, y * 64 + 64))), 255)
            pals.append(pal)
            desl.append(len(dados))
            dados += px
    return b"MOS V1  " + struct.pack("<4H2I", im.width, im.height, c, l, 64, 24) + b"".join(pals) + struct.pack(f"<{len(desl)}I", *desl) + dados


def gravar_bam(ciclos):
    """ciclos = [[imagem ou (imagem, cx, cy), ...], ...]"""
    quadros = [q if isinstance(q, tuple) else (q, 0, 0) for c in ciclos for q in c]
    # uma paleta so para o BAM inteiro: quantiza todos os quadros juntos
    folha = Image.new("RGBA", (max(q[0].width for q in quadros), sum(q[0].height for q in quadros)))
    y = 0
    for q, _, _ in quadros:
        folha.paste(q, (0, y))
        y += q.height
    pal, px = indexar(folha, 255)
    of, larg = 24, folha.width
    op = of + len(quadros) * 12 + len(ciclos) * 4
    ol = op + 1024
    od = ol + len(quadros) * 2
    ent, dados, y = b"", b"", 0
    for q, cx, cy in quadros:
        ent += struct.pack("<HHhhI", q.width, q.height, cx, cy, (od + len(dados)) | 0x80000000)
        dados += b"".join(px[(y + k) * larg:(y + k) * larg + q.width] for k in range(q.height))
        y += q.height
    cs, n = b"", 0
    for c in ciclos:
        cs += struct.pack("<HH", len(c), n)
        n += len(c)
    return (b"BAM V1  " + struct.pack("<HBB3I", len(quadros), len(ciclos), 0, of, op, ol) + ent + cs + pal
            + struct.pack(f"<{len(quadros)}H", *range(len(quadros))) + dados)


def com_borda_da_escola(ciclos):
    """Mais um quadro (4) em cada ciclo: o "escolhido" com vermelho e verde trocados, a borda verde que a criacao promete ao mago especialista (P206)."""
    r = []
    for qs in ciclos:
        vm, vd, az, alfa = qs[2].convert("RGBA").split()
        r.append([*qs, Image.merge("RGBA", (vd, vm, az, alfa))])
    return r


class Arte:
    def __init__(self, jogo):
        self.jogo = jogo

    def mos(self, n):
        return t.mos(self.jogo.ler(n, "MOS"))

    def bam(self, n):
        return t.Bam(self.jogo.ler(n, "BAM"))

    def ciclos(self, n, ordem=None, ciclos=None):
        """Os ciclos do BAM ampliados; ordem = quadros do IWD2 na ordem do motor (solto, preso, escolhido, desligado)."""
        b = self.bam(n)
        r = []
        for c in ciclos if ciclos is not None else range(len(b.ciclos)):
            qs = [b.quadro(q) for q in b.ciclos[c] if q < len(b.quadros)]
            r.append([ampliar(qs[min(i, len(qs) - 1)]) for i in (ordem or range(len(qs)))])
        return r

    def baixo(self):
        """Faixa de baixo, 1366x214: centro de 800 (acoes e mensagens) e as asas da tela de 1024."""
        f = Image.new("RGBA", (1366, 214))
        y = 0
        for centro, largo, h in (("GACTN008", "GACTN118", 77), ("GCOMM008", "GCOMM118", 137)):
            f.paste(ampliar(self.mos(centro), 1024, h), (171, y))
            g = self.mos(largo)
            f.paste(ampliar(g.crop((0, 0, 112, g.height)), 171, h), (0, y))
            f.paste(ampliar(g.crop((912, 0, 1024, g.height)), 171, h), (1195, y))
            y += h
        caixa = ampliar(self.bam("GUIBTBUT").quadro(0))  # molduras: no IWD2 o espaco sem acao tambem aparece
        for i in range(12):
            f.alpha_composite(caixa, (171 + esc(6 + 41 * i), esc(12)))
        return f

    def inventario(self):
        """GUIINV08 sem a faixa de baixo. O chao daqui tem 8 lugares (la 6) e a mochila 16 (la 24): o chao ganha a terceira coluna
        e a terceira fileira da mochila vira a placa de avisos e de combate."""
        f = self.mos("GUIINV08").crop((0, 0, 800, 433))
        fileira = f.crop((568, 226, 690, 266))
        for y in (297, 337, 377):
            f.paste(fileira, (568, y))
        placa = f.crop((24, 200, 228, 238))
        for x0, x1 in ((251, 401), (404, 554)):
            f.paste(placa.resize((x1 - x0, 38), Image.LANCZOS), (x0, 378))
        return ampliar(f, 1024, 554)

    def ficha(self):
        """GUIREC08: as duas colunas de valor viram uma, para caber a forca excepcional (18/76)."""
        f = self.mos("GUIREC08").crop((0, 0, 800, 433))
        for y in (78, 116, 155, 193, 233, 271):
            f.paste(f.crop((308, y, 334, y + 30)).resize((36, 30), Image.LANCZOS), (330, y))
        return ampliar(f, 1024, 554)

    def rolagem(self):
        """No motor daqui o quadro 4 e o puxador e o 5 e o trilho; no IWD2 e o contrario. O trilho vai pintado e comprido: ele e lido na altura
        da lista inteira e, passando do fim do quadro, o motor pinta pedacos de outras artes."""
        qs = self.ciclos("GCOMMSB")[0]
        return [*qs[:4], qs[5], ampliar(self.mos("GUISPL08").crop((708, 96, 720, 392)), 15, 448)]

    def livro(self):
        """(GUISPL08 sem as linhas da lista da direita, uma linha, a da contingencia): a lista rola com as molduras, entao elas saem do fundo."""
        f = self.mos("GUISPL08").crop((0, 0, 800, 433))
        linha = ampliar(f.crop((491, 77, 704, 119)), 272, 53)
        f.paste(f.crop((24, 84, 226, 404)).resize((213, 334), Image.LANCZOS), (491, 77))
        seq = f.copy()  # contingencia: a grade vira uma placa lisa, com a barra de madeira repetida no meio
        seq.paste(seq.crop((24, 84, 226, 384)).resize((230, 308), Image.LANCZOS), (252, 78))
        seq.paste(f.crop((250, 47, 484, 77)), (250, 223))
        return ampliar(f, 1024, 554), linha, ampliar(seq, 1024, 554)

    def encaixes(self):
        """Os encaixes do IWD2 com os nomes que o motor procura; as figuras de lugar vazio tem 42x42."""
        r = {"STONSLOT.BAM": 52, "UI2SLOT.BAM": 46}
        b = self.bam("STONSLOT")
        r = {n: gravar_bam([[ampliar(b.quadro(q), t_, t_) for q in b.ciclos[c]] for c in range(4)]) for n, t_ in r.items()}
        for n in ("AMUL", "ARM", "BELT", "BOOT", "CLOK", "GLET", "HELM", "QUIV", "RING", "SHIL", "WEAP"):
            r[f"STON{n}.BAM"] = gravar_bam([[ampliar(self.bam(f"STON{n}").quadro(0), 42, 42)]])
        return r

    def quadro_em(self, im, x, y, w, h, de=("GUWBTP38", (105, 6, 673, 236)), borda=4):
        """Cola em im uma caixa escura com a moldura do IWD2, sem deformar a borda."""
        f = self.mos(de[0]).crop(de[1])
        b = borda
        c = f.crop((b, b, b + min(w, f.width - 2 * b), b + min(h, f.height - 2 * b))).resize((w - 2 * b, h - 2 * b), Image.LANCZOS)
        im.paste(c, (x + b, y + b))
        im.paste(f.crop((b, 0, b + w - 2 * b, b)), (x + b, y))
        im.paste(f.crop((b, f.height - b, b + w - 2 * b, f.height)), (x + b, y + h - b))
        for k in range(0, h - 2 * b, f.height - 2 * b):  # caixa mais alta que o modelo: a borda se repete
            t_ = min(f.height - 2 * b, h - 2 * b - k)
            im.paste(f.crop((0, b, b, b + t_)), (x, y + b + k))
            im.paste(f.crop((f.width - b, b, f.width, b + t_)), (x + w - b, y + b + k))
        for fx, dx in ((0, x), (f.width - b, x + w - b)):
            for fy, dy in ((0, y), (f.height - b, y + h - b)):
                im.paste(f.crop((fx, fy, fx + b, fy + b)), (dx, dy))

    def fala(self):
        """GUWBTP38 com o retrato do tamanho do jogo (70x110) no lugar do quadradinho de 42."""
        f = self.mos("GUWBTP38")
        self.quadro_em(f, 18, 20, 78, 118)
        return ampliar(f, 1024, 364)

    def aviso(self):
        """O aviso do diario (500x140): pedra da faixa de mensagens em volta e a caixa escura dela dentro; o motor desenhava uma moldura de cobre."""
        pedra = self.mos("STONEOPT").crop((497, 329, 552, 363))
        f = Image.new("RGBA", (390, 109))
        for i in range(0, 390, pedra.width):
            for k in range(0, 109, pedra.height):
                p = pedra.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if (i // pedra.width) % 2 else pedra
                f.paste(p.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if (k // pedra.height) % 2 else p, (i, k))
        self.quadro_em(f, 7, 7, 376, 95)
        return ampliar(f, 500, 140)

    def painel(self, fundo):
        """O painel da direita dos mapas (144 de largura) levado de 433 a 600 de altura, com um vao de pedra para as opcoes e os botoes."""
        d = self.mos(fundo).crop((656, 0, 800, 433))
        p = Image.new("RGBA", (144, 600))
        p.paste(d.crop((0, 0, 144, 266)), (0, 0))
        p.paste(d.crop((0, 266, 144, 433)), (0, 433))
        p.paste(d.crop((0, 60, 144, 227)), (0, 266))
        pedra = self.mos("GUIMAPGM").crop((22, 156, 256, 240)).transpose(Image.Transpose.ROTATE_90).crop((0, 0, 84, 118))
        p.paste(pedra.resize((119, 167), Image.LANCZOS), (7, 266))
        return p

    def mapa(self):
        p = self.painel("GUIMAPAB")
        p.paste(p.crop((4, 50, 126, 80)), (4, 276))
        return ampliar(p, 184, 768)

    def mundi(self):
        """GUIMAPWB esticada sem deformar: 1067x600 (1366x768), com o meio da moldura repetido."""
        g = self.mos("GUIMAPWB").crop((0, 0, 800, 433))
        f = Image.new("RGBA", (1067, 600))
        cima, baixo = g.crop((20, 0, 640, 15)), g.crop((20, 419, 640, 433))
        for x in range(0, 923, 620):
            f.paste(cima, (x, 0))
            f.paste(baixo, (x, 586))
        esq = g.crop((0, 15, 17, 419))
        for y in range(15, 586, 404):
            f.paste(esq.crop((0, 0, 17, min(404, 586 - y))), (0, y))
        f.paste(g.crop((0, 0, 20, 15)), (0, 0))
        f.paste(g.crop((0, 419, 20, 433)), (0, 586))
        f.paste(self.painel("GUIMAPWB"), (923, 0))
        return ampliar(f, 1366, 768)

    def opcoes(self):
        """STONEOPT com sete botoes: a vaga do oitavo (filmes) vira pedra."""
        f = self.mos("STONEOPT")
        pedra = f.crop((497, 329, 552, 363))
        for i in range(5):
            f.paste(pedra.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if i % 2 else pedra, (494 + 48 * i, 296))
        return ampliar(f, 1024, 554)

    def opcoes_paginas(self):
        """GUIOPT 6 a 12 desmontadas: o fundo so com pedra e a caixa da explicacao, e cada linha numa peca, porque o jogo tem mais opcoes que o IWD2."""
        som, vozes, msg = (self.mos(n).crop((0, 0, 800, 433)) for n in ("GOPSNDB", "GOPSNDSB", "GOPFBKB2"))
        pedra = som.crop((62, 281, 432, 365))

        def calcar(f, x, y, w, h):
            """Cobre a area com a pedra lisa, espelhada em cada volta para a emenda nao aparecer."""
            for i in range(0, w, pedra.width):
                for k in range(0, h, pedra.height):
                    p = pedra if i == 0 else pedra.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                    p = p.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if (k // pedra.height) % 2 == 0 else p
                    f.paste(p.crop((0, 0, min(p.width, w - i), min(p.height, h - k))), (x + i, y + k))

        lisa = som.copy()
        calcar(lisa, 62, 64, 370, 217)
        jogo = lisa.copy()  # jogabilidade: a caixa acaba antes, para caberem dois botoes
        pe = lisa.crop((430, 300, 736, 332))
        calcar(jogo, 430, 268, 306, 66)
        jogo.paste(pe, (430, 238))
        lista = lisa.copy()
        calcar(lista, 430, 64, 306, 270)
        inicio = Image.new("RGBA", (1366, 768), (0, 0, 0, 255))
        inicio.paste(self.baixo(), (0, 554))
        inicio.paste(ampliar(self.mos("STONEOPT"), 1024, 554), (171, 0))
        b = self.bam("GBTNOPT3")
        liga = [ampliar(b.quadro(i), 29, 31) for i in (0, 0, 3)]
        tecla = ampliar(som.crop((71, 217, 390, 242)), 556, 32)
        puxa = ampliar(self.bam("GUISLDR").quadro(0))
        return {
            **{f"{n}.MOS": gravar_mos(im) for n, im in (("UI2OPCAO", ampliar(lisa, 1024, 554)), ("UI2OPJOG", ampliar(jogo, 1024, 554)), ("UI2OPLIS", ampliar(lista, 1024, 554)),
                                                       ("UI2INICI", inicio), ("UI2OPTRI", ampliar(self.mos("GUISLDR"), 182, 32)))},
            **{f"{n}.BAM": gravar_bam([[ampliar(f.crop(c), w, 32)]]) for n, f, c, w in (
                ("UI2OPBAR", som, (71, 67, 417, 92), 443), ("UI2OPLIN", som, (71, 217, 390, 242), 408),
                ("UI2OPMEI", vozes, (71, 187, 214, 212), 184), ("UI2OPTIT", vozes, (71, 157, 241, 182), 218), ("UI2OPFAI", msg, (71, 125, 417, 150), 443))},
            "UI2OPTEC.BAM": gravar_bam([[tecla.crop((0, 0, 278, 32)), tecla.crop((278, 0, 556, 32))]]),  # inteira (556) o motor nao pinta
            "UI2OPLIG.BAM": gravar_bam([liga]),
            "UI2OPPUX.BAM": gravar_bam([[puxa] * 4]),
        }

    def loja(self):
        """GUISTORE em pedacos: a pagina (126 a 650), a coluna da direita e, por baixo, as placas da esquerda. As molduras das linhas saem do fundo
        e rolam com a lista."""
        vend, iden, quar, bebe, lado = (self.mos(n).convert("RGBA") for n in ("GUISTBSB", "GUISTIDB", "GUISTROB", "GUISTDRB", "GUISTBBB"))
        liso = iden.crop((400, 79, 617, 410))

        def limpo(f, *caixas):
            f = f.crop((0, 0, 800, 433))
            for x, y, w, h in caixas:
                f.paste(liso.resize((w, h), Image.LANCZOS), (x, y))
            return ampliar(f.crop((126, 0, 650, 433)), 671, 554)

        linha = ampliar(vend.crop((134, 110, 352, 154)), 279, 56)
        medio, bebida = self.bam("GBTNMED2"), []
        for q in (1, 0):  # solto e escolhido
            f = bebe.crop((134, 109, 352, 147))
            b = medio.quadro(medio.ciclos[0][q]).convert("RGBA")
            f.paste(b, (61, 2), b)
            bebida.append(ampliar(f, 279, 49))
        mais = self.bam("GBTNPLUS")
        return {
            **{f"{n}.MOS": gravar_mos(im) for n, im in (
                ("UI2LVEND", limpo(vend, (133, 110, 220, 267), (399, 110, 220, 267))), ("UI2LIDEN", limpo(iden, (133, 110, 220, 267))),
                ("UI2LDOAR", limpo(iden, (133, 110, 240, 267))), ("UI2LQUAR", limpo(quar)), ("UI2LBEBE", limpo(bebe, (133, 108, 220, 302))),
                ("UI2LTRES", ampliar(vend.crop((650, 0, 800, 380)), 192, 486)), ("UI2LUM", ampliar(iden.crop((650, 0, 800, 380)), 192, 486)),
                ("UI2LLADO", ampliar(lado.crop((0, 0, 126, 433)), 161, 554)), ("UI2LPE", ampliar(lado.crop((650, 380, 800, 433)), 192, 68)))},
            "UI2LLIN.BAM": gravar_bam([[linha]]),
            "UI2LBEB.BAM": gravar_bam([bebida]),
            "UI2LABA.BAM": gravar_bam(self.ciclos("GUISTBBC", (1, 2, 0, 1))),
            "UI2QUART.BAM": gravar_bam([self.ciclos(n, (0, 0, 0, 1))[0] for n in ("ROOMPEAS", "ROOMMERC", "ROOMDELU", "ROOMNOBE")]),
            "UI2TUDO.BAM": gravar_bam([[ampliar(mais.quadro(mais.ciclos[0][i]), 20, 29) for i in (1, 2, 0, 3)]]),
        }

    def criacao(self):
        """As janelas GUICG. A coluna das listas e so pedra (GUIGDB): as linhas rolam com a moldura."""
        tal, atr = self.mos("GUIFEAT").convert("RGBA"), self.mos("GUIABB").convert("RGBA")
        for y in range(6):  # um valor so por atributo: o nome toma a primeira casa
            linha = tal.crop((22, 90, 236, 126))
            atr.paste(linha.crop((0, 0, 176, 36)), (22, 90 + 36 * y))
        return {
            **{f"{n}.MOS": gravar_mos(ampliar(im)) for n, im in (("UI2CG", self.mos("GUICGB")), ("UI2CGLIS", self.mos("GUIGDB")), ("UI2CGSEX", self.mos("GUISEX")),
                                                                ("UI2CGRET", self.mos("GUIAPB")), ("UI2CGTXT", self.mos("GUICLST")), ("UI2CGEXP", self.mos("GUICEXP")),
                                                                ("UI2CGNOM", self.mos("GUICNAME")), ("UI2CGATR", atr))},
            "UI2APAR.MOS": gravar_mos(self.aparencia()),
            "UI2CABEC.BAM": gravar_bam([[ampliar(tal.crop((20, 50, 277, 89)), 329, 50)]]),
            "UI2CGLIN.BAM": gravar_bam([[ampliar(tal.crop((22, 90, 236, 126)), 274, 46)]]),
            "UI2CGLIA.BAM": gravar_bam([[ampliar(self.mos("GUIFEAT2").convert("RGBA").crop((22, 90, 236, 126)), 274, 46)]]),
            "UI2MAIS.BAM": gravar_bam(self.ciclos("GBTNPLUS", (1, 2, 0, 3), [0])),
            "UI2MENOS.BAM": gravar_bam(self.ciclos("GBTNMINS", (1, 2, 0, 3), [0])),
            "UI2PONTO.BAM": gravar_bam(self.ciclos("GUIPFC")),
            "UI2MAGQ.BAM": gravar_bam(com_borda_da_escola(self.ciclos("SPLBUT", (1, 2, 0, 3)))),
            "UI2PORTA.BAM": gravar_bam(self.ciclos("GBTNPOR", (0, 1, 0, 0))),
        }

    def aparencia(self):
        """A janela de modelo e cores, que o IWD2 nao tinha: a moldura da pagina da criacao com caixas escuras no lugar das placas dela."""
        f = self.mos("GUICGB").convert("RGBA")
        pedra = f.crop((255, 106, 544, 526))
        for i in range(3):  # a pedra do meio, espelhada, no lugar das duas colunas
            f.paste((pedra if i % 2 else pedra.transpose(Image.Transpose.FLIP_LEFT_RIGHT)).crop((0, 0, min(289, 784 - 16 - 289 * i), 420)), (16 + 289 * i, 106))
        for x, y, w, h in ((22, 113, 238, 372), (266, 113, 517, 141), (266, 256, 517, 53), (266, 311, 517, 202)):
            self.quadro_em(f, x, y, w, h)
        return ampliar(f)

    def pele(self, jogo):
        """As artes que as telas ainda sem desenho proprio usam, na pedra do IWD2 (pele_iwd2.py)."""
        b = self.bam("GBTNSTD")
        r = pele_iwd2.pele(jogo, self.mos("GUISRSVB"), [b.quadro(b.ciclos[0][i]) for i in (1, 2, 0, 3)], self.rolagem(), ampliar(self.mos("GUICHP1B")))
        antes, (qs, cs) = r["DONATE.BAM"]
        r["UI2PRATO.BAM"] = (antes, ([(ampliar(q[0].convert("RGBA"), 290, 249), 0, 0) for q in qs], cs))  # a coluna do IWD2 e mais estreita que o prato
        return r

    def tudo(self):
        roda = self.ciclos("GCOMMBTN", (0, 1, 0, 0))
        globo = [ampliar(self.bam("CGEAR").quadro(i)) for i in range(32)]
        inv = self.inventario()
        livro, linha, seq = self.livro()
        return {
            **self.encaixes(),
            **self.loja(),
            **self.opcoes_paginas(),
            **self.criacao(),
            "UI2INV.MOS": gravar_mos(inv),
            "UI2PESO.MOS": gravar_mos(inv.crop((487, 358, 537, 380))),
            "UI2LIVRO.MOS": gravar_mos(livro),
            "UI2SEQ.MOS": gravar_mos(seq),
            "UI2LINHA.BAM": gravar_bam([[linha]]),
            "UI2ABCLA.BAM": gravar_bam(self.ciclos("GBTNSPB1", (1, 2, 0, 3))),
            "UI2NIVEL.BAM": gravar_bam(self.ciclos("GBTNSPB2", (1, 2, 0, 1))),
            "UI2SETA.BAM": gravar_bam(self.ciclos("GBTNSPB3", (0, 1, 0, 0))),
            "UI2FICHA.MOS": gravar_mos(self.ficha()),
            **{f"{n}.MOS": gravar_mos(ampliar(self.mos(m))) for n, m in (("UI2ITEM", "GIITMH08"), ("UI2HAB", "GUIINVAB"), ("UI2INFO", "GUISTATS"),
                                                                        ("UI2BIO", "GUICHISB"), ("UI2MAGIA", "GUISPLHB"), ("UI2CAIXA", "GUCONTB8"),
                                                                        ("UI2MORTE", "GUDEATH8"),
                                                                        ("UI2ANOTA", "GUIMAPGM"), ("UI2SALVO", "GUISRSVB"), ("UI2SALVA", "GUISRRQB"))},
            "UI2OPCOE.MOS": gravar_mos(self.opcoes()),
            "UI2OPB.BAM": gravar_bam(self.ciclos("GBTNLRG2", (1, 2, 0, 3))),
            "UI2BFRM.BAM": gravar_bam(self.ciclos("GBTNBFRM", (1, 2, 0, 3))),
            "UI2FALA.MOS": gravar_mos(self.fala()),
            "UI2AVISO.MOS": gravar_mos(self.aviso()),
            "UI2DIARI.MOS": gravar_mos(ampliar(self.mos("GUIJRNL").crop((0, 0, 800, 434)), 1024, 554)),
            "UI2MAPA.MOS": gravar_mos(self.mapa()),
            "UI2MUNDI.MOS": gravar_mos(self.mundi()),
            "UI2OPC.BAM": gravar_bam(self.ciclos("GBTNOPT1", (1, 2, 1, 3)) + self.ciclos("GBTNOPT1", (0, 2, 0, 3))),  # ciclo 1 = aceso
            "UI2VIRA.BAM": gravar_bam(self.ciclos("GBTNJBTN", (1, 2, 0, 3))),
            "UI2ESFER.BAM": gravar_bam(self.ciclos("GUIMAPWC", (0, 1, 0, 0), [0])),
            "UI2MARCA.BAM": gravar_bam([[ampliar(b.quadro(b.ciclos[c][i]), 45, 42) for i in (0, 1, 2, 0)] for b in [self.bam("FLAG1")] for c in range(8)]),
            "UI2NOTA.BAM": gravar_bam(self.ciclos("FLAG1", (0, 1, 2, 0))),
            "UI2ABA.BAM": gravar_bam(self.ciclos("GBTNRECB", (1, 2, 0, 1))),
            "UI2MED.BAM": gravar_bam(self.ciclos("GBTNMED", (1, 2, 0, 3))),
            "UI2GRA.BAM": gravar_bam(self.ciclos("GBTNLRG", (1, 2, 0, 3))),
            "UI2COR.BAM": gravar_bam(self.ciclos("INVBUT2", (0, 1, 0, 0), [0])),
            "UI2BAIXO.MOS": gravar_mos(self.baixo()),
            "UI2RODA.BAM": gravar_bam(roda),
            "UI2GLOBO.BAM": gravar_bam([globo]),
            "UI2BTN.BAM": gravar_bam(self.ciclos("GBTNSTD", (1, 2, 0, 3))),
            "UI2ROLA.BAM": gravar_bam([self.rolagem()]),
            "UI2VIDA.BAM": gravar_bam([[ampliar(self.bam("GUIHITPT").quadro(i), 58, 5) for i in range(5)]]),
        }


def gravar_pele(par):
    n, d = par
    return n, gravar_mos(d) if n.endswith("MOS") else gravar_bam([[d[0][q] for q in c] for c in d[1]])


def montar(saida=MOD, jogo=None, rapido=False):
    """jogo: a pasta sem o mod instalado, de onde saem as artes que so mudam de cor. rapido: aproveita a arte da montagem anterior."""
    t.fora_do_projeto(saida)
    if rapido and (saida / "arte").is_dir():
        shutil.copytree(FONTE, saida, dirs_exist_ok=True)
        return sorted(f.name for f in (saida / "arte").iterdir())
    if saida.exists():
        shutil.rmtree(saida)
    shutil.copytree(FONTE, saida)
    (saida / "arte").mkdir()
    arte = Arte(t.Jogo()).tudo()
    if jogo:
        with ProcessPoolExecutor(4) as gente:  # reduzir as cores e o que demora
            arte.update(gente.map(gravar_pele, [(n, d) for n, (_, d) in Arte(t.Jogo()).pele(jogo).items()], chunksize=4))
    for n, d in arte.items():
        (saida / "arte" / n).write_bytes(d)
    return sorted(arte)


def bloco(menu, nome):
    """O texto do menu inteiro no ui.menu, ou None."""
    m = re.search(rf"^[ \t]*name[ \t]+['\"]{re.escape(nome)}['\"]", menu, re.M)
    if not m:
        return None
    a = [x.start() for x in re.finditer(r"^menu", menu[:m.start()], re.M)][-1]
    return menu[a:menu.index("\n}", m.start()) + 2]


PECA = re.compile(r"\n\t\w+\n\t\{\n(?:(?!\t\})[^\n]*\n)*\t\}")


def sem_pintura(menu):
    """o menu sem o que o univo_item e o univo_bolsa poem de proposito (o botao da tinta e a cor por cima dos icones) e sem linha vazia"""
    menu = PECA.sub(lambda m: "" if re.search(r"\buvIt(Ic|Abre)", m[0]) else m[0], menu)
    return "\n".join(x.rstrip() for x in menu.splitlines() if x.strip())


def com_caixas(texto):
    from retratos_da_equipe import telas
    return telas(texto.encode("utf-8")).decode("utf-8")


def sem_as_cores(menu):
    """o menu sem as opcoes que o univo_eet poe de proposito em Todas as Opcoes: a cor das falas (2240) e as duas do alinhamento (2200); nem o titulo no lugar da classe (2720)"""
    for nome in ("Cores nas Respostas", "Alinhamento Pelos Atos", "Queda do Paladino e do (?:Patrulheiro|Mateiro)"):
        menu = re.sub(rf"\n\t\{{'{nome}', [^\n]*'Univo Fala'[^\n]*, [01]\}},(?=\n)", "", menu, count=1)
    # o 2720 (P385) troca a classe pelo titulo de cada um na ficha e no inventario: titulos_na_ficha.py confere as tres linhas
    return re.sub(r"uvTitulo\((characters\[\w+\])\)", r"\1.class", menu)


NOMES_DE_ANTES = "{'Rafael Parise', 'Elowen Aster', 'Valkyrja Hilde', 'Astrid Siefried', 'Kaira Solveig', 'Boddil Gunnhildr',\n\t\t\t"


def conferir(jogo):
    ov = {f.name.upper(): f for f in (jogo / "override").iterdir()}
    menu = ov["UI.MENU"].read_text(encoding="utf-8", errors="replace")
    # reinstalar a interface a poe DEPOIS do univo_aparencia, e o menu dela apaga a ficha das racas novas na criacao (25/12/2026)
    fora = [] if "uvRacaInfo(" in menu or not re.search(r"^~UNIVO_APARENCIA/\S+ #0 #2 ", (jogo / "WeiDU.log").read_text(errors="replace"), re.M | re.I) else \
        ["ui.menu sem uvRacaInfo (racas novas): rode refazer_aparencia.sh COPIA --sem-corpos e depois instalar_na_prova.sh COPIA 975 980"]
    menu = menu.replace("uvRacaInfo(chargen.information)", "zzCreateCharInfo(chargen.information)")  # troca de proposito do univo_aparencia (racas novas)
    menu = re.sub(r"Infinity_P(?:ush|op)Menu\('UV_CONVIDADOS'\) ", "", menu)  # o 1650 abre e fecha os retratos dos convidados junto da barra
    menu = sem_as_cores(menu)
    import iwd2_menus  # ela importa este modulo
    # menus/ sai de iwd2_menus.py: sem gerar de novo, a instalacao leva o menu velho e nada reclama (24/12/2026)
    gerados = iwd2_menus.menus()
    falhas = fora + [f"menus/{n}.menu velho: rode ferramentas/iwd2_menus.py" for n, x in gerados.items()
              if not (FONTE / "menus" / f"{n}.menu").is_file() or (FONTE / "menus" / f"{n}.menu").read_text(encoding="utf-8").strip() != x.strip()]
    com_1360 = re.search(r"^~UNIVO_EET/\S+ #0 #1360 ", (jogo / "WeiDU.log").read_text(errors="replace"), re.M | re.I)
    for f in sorted((FONTE / "menus").glob("*.menu")):
        texto = f.read_text(encoding="utf-8").strip()
        if f.stem == "CHARGEN" and texto not in menu:  # a interface instalada antes de 30/12 so conhece os nomes de hoje da equipe: com o 2690 da a mesma ordem
            texto = texto.replace(NOMES_DE_ANTES, "{").replace("lugar[v] = (k - 1) % 6 + 1 end", "lugar[v] = k end").replace("'Bodil Hornraven'}) do -- os nomes de antes e os de hoje", "'Bodil Hornraven'}) do")
        if f.stem == "UV_TALENTOS" and not com_1360 and not bloco(menu, f.stem):
            continue  # a janela dos talentos so existe com o 1360 do univo_eet, que entra depois da interface (26/12: parou a montagem por ela)
        # o retratos_da_equipe.py --ligar (P373) da a caixa dos seis retratos a proporcao da imagem: a mesma conta vai no do projeto (01/01/2027)
        if texto not in menu and com_caixas(texto) not in menu and sem_pintura(texto) != sem_pintura(bloco(menu, f.stem) or ""):
            falhas.append(f"menu {f.stem} nao e o do projeto")
        for tipo, nome in re.findall(r"\b(bam|mosaic|scrollbar)\s+['\"]?(UI2\w+)", texto):
            if f"{nome}.{'MOS' if tipo == 'mosaic' else 'BAM'}" not in ov:
                falhas.append(f"{f.stem}: falta a arte {nome}")
    return falhas


def weidu(jogo, *args):
    p = subprocess.run(["./weidu", TP2, "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", *args],
                       cwd=jogo, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
    (jogo.parent / f"weidu-iwd2_ui-{jogo.name}.log").write_text(p.stdout + p.stderr)
    return p


def instalado(jogo):
    return bool(re.search(r"^~IWD2_UI/", (jogo / "WeiDU.log").read_text(errors="replace"), re.M | re.I))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("montar", "instalar", "tirar", "conferir"))
    p.add_argument("jogo", type=Path, nargs="?")
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--final", action="store_true")
    p.add_argument("--rapido", action="store_true", help="so os menus mudaram: usa a arte da montagem anterior")
    a = p.parse_args(argv)
    if a.acao == "montar":
        print(f"{MOD}: {', '.join(montar())}")
        return 0
    if not a.jogo or not (a.jogo / "WeiDU.log").is_file():
        p.error("diga a pasta do jogo (com WeiDU.log)")
    jogo = a.jogo.resolve()
    if a.acao == "conferir":
        f = conferir(jogo) + ([] if instalado(jogo) else ["iwd2_ui fora do WeiDU.log"])
        print("\n".join(f) or "iwd2_ui: tudo no lugar")
        return 1 if f else 0
    if jogo == FINAL.resolve() and not a.final:
        print("RECUSADO: a versao final so muda com o Rafael (--final)")
        return 2
    tem = instalado(jogo)
    if not a.aplicar:
        print(f"simulacao: {a.acao} em {jogo} (instalado agora: {'sim' if tem else 'nao'})")
        return 0
    if tem:
        weidu(jogo, "--force-uninstall", "0")
    if a.acao == "tirar":
        return 1 if instalado(jogo) else 0
    montar(jogo=jogo, rapido=a.rapido and jogo != FINAL.resolve())
    if (jogo / "iwd2_ui").exists():
        guarda = jogo / "iwd2_ui" / "backup"
        if guarda.exists():
            shutil.copytree(guarda, MOD / "backup", dirs_exist_ok=True)
        shutil.rmtree(jogo / "iwd2_ui")
    shutil.copytree(MOD, jogo / "iwd2_ui")
    r = weidu(jogo, "--force-install", "0")
    if not instalado(jogo):
        print("\n".join((r.stdout + r.stderr).splitlines()[-25:]))
        return 1
    f = conferir(jogo)
    print("\n".join(f) or "iwd2_ui instalado e conferido")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main())
