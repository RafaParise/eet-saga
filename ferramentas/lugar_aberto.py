#!/usr/bin/env python3
"""lugar_aberto.py - onde uma cena de prova cabe inteira na tela sem nada na frente (so le).

Uma casa tampava os conjuradores da prova do P343 (29/12/2026). Procura, nas areas ao ar livre, um retangulo de chao livre
(mapa de busca), fora de todo poligono que tampa gente (.wed) e longe de atores, passagens e baus.
Uso: python3 ferramentas/lugar_aberto.py COPIA [--larg 1100] [--alt 460]      uma linha por area, a de menos gente primeiro
"""
import argparse
import struct
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

FOLGA = 150  # distancia minima do retangulo a gente, passagem e bau
AREA, CENTRO = "bg5600", (614, 374)  # a unica sem ninguem (29/12/2026); `conferir` garante que segue livre na copia
TELA, ESCALA = (640, 360), 0.9375  # onde CENTRO cai na foto de 1280x720, e pontos da foto por ponto do jogo (medido na foto, 29/12)


def tampos(w):
    """caixas (x1, x2, y1, y2) dos poligonos do .wed"""
    o = struct.unpack_from("<I", w, 0x14)[0]
    n, p = struct.unpack_from("<II", w, o)
    return [struct.unpack_from("<4H", w, p + 18 * i + 10) for i in range(n)]


def procurar(linhas, caixas, pontos, larg, alt):
    """centro do primeiro retangulo livre, ou None; varre de 4 em 4 casas com soma acumulada"""
    H, W = len(linhas), len(linhas[0])
    mau = [[v in pl.BLOQUEADO or v == pl.SAIDA for v in l] for l in linhas]
    for x1, x2, y1, y2 in caixas + [(x - FOLGA, x + FOLGA, y - FOLGA, y + FOLGA) for x, y in pontos]:
        for y in range(max(0, y1 // pl.LY), min(H, y2 // pl.LY + 1)):
            for x in range(max(0, x1 // pl.LX), min(W, x2 // pl.LX + 1)):
                mau[y][x] = True
    s = [[0] * (W + 1)]
    for l in mau:
        linha, soma = [0], 0
        for x, v in enumerate(l):
            soma += v
            linha.append(s[-1][x + 1] + soma)
        s.append(linha)
    w, h = -(-larg // pl.LX), -(-alt // pl.LY)
    for y in range(0, H - h, 4):
        for x in range(0, W - w, 4):
            if s[y + h][x + w] - s[y][x + w] - s[y + h][x] + s[y][x] == 0:
                return x * pl.LX + larg // 2, y * pl.LY + alt // 2
    return None


def area(l, n, larg, alt):
    """(quantas pessoas, area, centro) ou None"""
    d = l.ler(n, "are")
    if len(d) < 0x11C or not struct.unpack_from("<H", d, 0x48)[0] & 1:
        return None
    b, w = l.ler(n + "sr", "bmp"), l.ler(res(d[8:16]) or n, "wed")
    if not b or not w:
        return None
    a = pl.ler_area(d)
    c = procurar(pl.ler_busca(b), tampos(w) + [(x1, x2, y1, y2) for x1, y1, x2, y2 in a["caixas"]], a["gente"] + a["baus"], larg, alt)
    return c and (len(a["gente"]), n, c)


def conferir(l, larg=1100, alt=460):
    """a cena das provas ainda cabe? (outra coisa instalada pode ter mudado a area)"""
    x = area(l, AREA, larg, alt)
    return bool(x) and x[2] == CENTRO


def fases(cria):
    """[(ms, Lua)]: vai ao lugar aberto e para no centro; a 3a fase e a cena VAZIA (foto dela); a 4a poe as criaturas"""
    from provar_reforma import eval_ as E
    x, y = CENTRO
    return [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (9000, f"game:SelectAll() uvC:MoveToArea('{AREA.upper()}')"),
            (3500, E(f"ActionOverride(Player1,JumpToPoint([{x}.{y}]))") + " " + E(f"MoveViewPoint([{x}.{y}],INSTANT)")), (2500, cria)]


VAZIA = "log:UVREF.fase.3[.] espera:2.2 foto:vazia"


def sumidos(vazia, foto, lugares, minimo=6):
    """indices dos lugares (deslocamento do centro) onde a foto e igual a da cena vazia: ninguem aparece ali"""
    d = ImageChops.difference(Image.open(vazia).convert("RGB"), Image.open(foto).convert("RGB")).convert("L")
    out = []
    for i, (x, y) in enumerate(lugares):
        cx, cy = round(TELA[0] + x * ESCALA), round(TELA[1] + y * ESCALA)
        if ImageStat.Stat(d.crop((cx - 22, cy - 60, cx + 22, cy + 8))).mean[0] < minimo:
            out.append(i)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia")
    ap.add_argument("--larg", type=int, default=1100)
    ap.add_argument("--alt", type=int, default=460)
    o = ap.parse_args(argv)
    l = Leitor(o.copia)
    achadas = []
    for n in l.nomes("are"):
        try:
            if x := area(l, n, o.larg, o.alt):
                achadas.append(x)
        except (ValueError, struct.error, IndexError) as e:
            print(f"{n}: {e}", file=sys.stderr)
    for g, n, (x, y) in sorted(achadas):
        print(f"{n} centro {x}.{y} pessoas {g}")
    return int(not achadas)


if __name__ == "__main__":
    sys.exit(main())
