#!/usr/bin/env python3
"""icones_da_equipe.py - P379 e P382: o icone proprio de cada item dos seis, nas cores da ficha do dono (nunca escreve no jogo).

O desenho vem do icone de um item do jogo (campo 'icone' do itens.json) com a paleta trocada; a folha de carvalho e os cogumelos, que o jogo nao tem, sao desenhados aqui.
'tinta' no itens.json: {"quente": cor, "fria": cor, "cinza": cor}, numeros da ranges12.bmp. Quente = couro, madeira e ouro; fria = verde e azul; cinza = metal. O que nao esta la fica como no jogo.
Toda cor usada tem de ser uma das 7 da ficha do dono, ou estar em 'cor_da_historia' com o motivo.
Uso: python3 ferramentas/icones_da_equipe.py JOGO DESTINO     grava DESTINO/<item>.bam e DESTINO/FOLHA.png
Saida 0 = um icone por item, todos diferentes entre si e com cor da ficha; 1 = o que falta
"""
import argparse
import colorsys
import io
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import objetos_das_biografias as o  # noqa: E402
from bam_foto import abre, cru  # noqa: E402
from iwd2_ui import gravar_bam  # noqa: E402

LADO, VEZES = 64, 8


def tipo_da_cor(r, g, b):
    h, s, _ = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return "cinza" if s < 0.2 else "quente" if h * 360 < 70 or h * 360 > 330 else "fria"


def na_escala(grau, claro):
    """a cor da escala de 12 tons (claro para escuro) no ponto 'claro' de 0 a 1"""
    x = (1 - min(1, max(0, claro))) * 11
    i = min(10, int(x))
    return tuple(round(grau[i][c] * (1 - x + i) + grau[i + 1][c] * (x - i)) for c in range(3))


def tingir(bam, tinta, graus):
    """o mesmo BAM com a paleta trocada; as cores 0 (transparente) e as quase pretas (sombra e contorno) ficam"""
    b = bytearray(abre(bam))
    p = int.from_bytes(b[16:20], "little")
    usadas = set(cru(bam, 0)[1]) - {0}
    cores = {i: (b[p + 4 * i + 2], b[p + 4 * i + 1], b[p + 4 * i]) for i in range(1, 256)}
    topo = {}
    for i in usadas:
        t = tipo_da_cor(*cores[i])
        topo[t] = max(topo.get(t, 60), max(cores[i]))
    for i, c in cores.items():
        t = tipo_da_cor(*c)
        if t in tinta and max(c) > 24:
            r, g, a = na_escala(graus[tinta[t]], max(c) / topo.get(t, 255))
            b[p + 4 * i:p + 4 * i + 3] = bytes((a, g, r))
    return bytes(b)


def tela():
    im = Image.new("RGBA", (LADO * VEZES, LADO * VEZES))
    return im, ImageDraw.Draw(im)


def acabar(im):
    """reduz, corta a borda mole e poe a sombra dos icones do jogo"""
    im = im.resize((LADO, LADO), Image.LANCZOS)
    alfa = im.getchannel("A").point(lambda v: 255 if v > 110 else 0)
    fora = Image.new("RGBA", im.size)
    fora.paste((0, 0, 0, 255), (2, 2), alfa)
    fora.paste(im.convert("RGB"), (0, 0), alfa)
    return fora


def folha(graus):
    im, d = tela()
    g, n = graus[32], 120
    meio = lambda t: (120 + 270 * t + 26 * math.sin(3 * t), 400 - 290 * t)  # noqa: E731  # a nervura, do cabo a ponta
    larg = lambda t: 95 * math.sin(math.pi * min(1, t * 1.02)) ** 0.7 * (0.72 + 0.28 * math.cos(2 * math.pi * 4 * t + 2.6))  # noqa: E731  # quatro lobos de cada lado
    lados = {s: [(meio(i / n)[0] + s * 0.73 * larg(i / n), meio(i / n)[1] + s * 0.68 * larg(i / n)) for i in range(n + 1)] for s in (-1, 1)}
    eixo = [meio(i / n) for i in range(n + 1)]
    d.polygon(lados[-1] + lados[1][::-1], fill=g[9], outline=g[9], width=14)
    d.polygon(lados[-1] + eixo[::-1], fill=g[4])
    d.polygon(lados[1] + eixo[::-1], fill=g[6])
    for k in range(4):
        t = (k + 0.62) / 4.6
        for s in (-1, 1):
            (x, y), f = meio(t), larg(t + 0.07) * 0.8
            a, b = meio(t + 0.07)
            d.line([(x, y), (a + s * 0.73 * f, b + s * 0.68 * f)], fill=g[2 if s < 0 else 4], width=7)
    d.line([(78, 446), *eixo], fill=g[2], width=11)
    return acabar(im)


def cogumelos(graus):
    im, d = tela()
    chapeu, pe = graus[151], graus[114]
    for x, y, r, h in ((185, 235, 78, 170), (350, 270, 62, 140), (262, 170, 104, 260)):
        d.polygon([(x - r * .24, y), (x + r * .24, y), (x + r * .34, y + h), (x - r * .34, y + h)], fill=pe[3])
        d.polygon([(x + r * .06, y), (x + r * .24, y), (x + r * .34, y + h), (x + r * .1, y + h)], fill=pe[6])
        d.ellipse((x - r, y - r * .2, x + r, y + r * .34), fill=pe[8])
        d.pieslice((x - r, y - r * .95, x + r, y + r * .95), 180, 360, fill=chapeu[5])
        d.pieslice((x - r * .92, y - r * .88, x + r * .35, y + r * .6), 180, 300, fill=chapeu[3])
        for a, b, q in ((-.45, -.4, .13), (.1, -.62, .15), (.5, -.3, .11)):
            d.ellipse((x + r * (a - q), y + r * (b - q), x + r * (a + q), y + r * (b + q)), fill=chapeu[0])
    d.ellipse((130, 395, 400, 450), fill=graus[136][5])
    return acabar(im)


DESENHOS = {"folha_elowen": folha, "cogumelos_valkyrja": cogumelos}


def faltas(itens, fichas, bams):
    for k, x in itens.items():
        if k not in bams:
            yield f"{k}: sem icone"
        for c in {*x.get("tinta", {}).values(), *x.get("cores", {}).values()} - set(fichas[x["dono"]]):
            if str(c) not in x.get("cor_da_historia", {}):
                yield f"{k}: a cor {c} nao e da ficha de {o.QUEM[x['dono']]}"
    vistos = {}
    for k, b in bams.items():
        if (outro := vistos.setdefault(b, k)) != k:
            yield f"{k}: icone igual ao de {outro}"


def cores_da_ficha(d):
    p = int.from_bytes(d[0x28:0x2C], "little")
    return tuple(d[p + 0x2C:p + 0x33])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("destino", type=Path)
    a = ap.parse_args(argv)
    if a.jogo.resolve() in {a.destino.resolve(), *a.destino.resolve().parents}:
        ap.error("o destino nao pode ser dentro do jogo")
    from lojas_itens import Leitor
    jogo, itens = Leitor(a.jogo), o.ler()[4]
    mapa = Image.open(io.BytesIO(jogo.ler("ranges12", "bmp"))).convert("RGB")
    graus = {c: [mapa.getpixel((i, c)) for i in range(12)] for c in range(mapa.height)}
    fichas = {f.stem.upper(): cores_da_ficha(f.read_bytes()) for f in (a.jogo / "characters").iterdir() if f.suffix.lower() == ".chr"}
    bams = {k: gravar_bam([[f(graus)]]) for k, f in DESENHOS.items() if k in itens}
    for k, x in itens.items():
        if x["icone"] and k not in DESENHOS:
            base = jogo.ler(jogo.ler(x["icone"], "itm")[0x3A:0x42].split(b"\0")[0].decode("latin-1"), "bam")
            if base:
                bams[k] = tingir(base, x.get("tinta", {}), graus)
    a.destino.mkdir(parents=True, exist_ok=True)
    chapa = Image.new("RGB", (1500, 145 * -(-len(itens) // 10)), (70, 75, 90))
    d = ImageDraw.Draw(chapa)
    for i, k in enumerate(itens):
        x, y = 5 + 150 * (i % 10), 5 + 145 * (i // 10)
        d.text((x, y), k, fill="yellow")
        if k in bams:
            (a.destino / f"{k}.bam").write_bytes(bams[k])
            (w, h), p, pal = cru(bams[k], 0)
            im = Image.new("RGBA", (w, h))
            im.putdata([(0, 0, 0, 0) if v == 0 else (*pal[v], 255) for v in p])
            z = 2 if max(w, h) > 40 else 3
            im = im.resize((w * z, h * z), 0)
            chapa.paste(im, (x, y + 12), im)
    chapa.save(a.destino / "FOLHA.png")
    r = list(faltas(itens, fichas, bams))
    print(*r, f"{len(bams)} icones de {len(itens)} itens; {len(r)} falta(s)", sep="\n")
    return int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
