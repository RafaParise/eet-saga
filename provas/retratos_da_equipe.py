#!/usr/bin/env python3
"""retratos_da_equipe.py - P373 da EET: os tres retratos de cada um dos seis, cada tamanho com o seu enquadramento (parise-linux, 30/12/2026)

Tudo sai dos originais grandes (BASE.jpg), nunca do .bmp de 210x330: quatro dos .bmp ja sao a imagem espremida, com o rosto 11% mais largo.
L (210x330) = quase a imagem toda, sem deformar. M (169x266) = busto. S (54x84) = o rosto enche o quadro e vai ESTICADO de proposito:
a barra da equipe desenha o arquivo inteiro numa caixa de 47x51 (medido em jogo, provar_tamanho_retrato.py) e devolve a proporcao certa.
O S so serve para a barra se o campo pequeno da ficha terminar em S (hoje o equipe_padrao.py grava M).
PRECO (visto em jogo): a miniatura do save usa o mesmo arquivo na proporcao normal, e la o S esticado sai comprido. Se o Rafael escolher a caixa estreita na barra: MOSTRA["S"] = TAMANHOS["S"] antes de recortar.
As caixas do rosto (testa ao queixo, bochecha a bochecha) foram marcadas a olho e valem so para aquele arquivo: trocou o .jpg, a digital nao bate e o programa recusa.
Quem usa: retratos_da_equipe.recortar(bytes do .bmp dele) devolve {S, M, L: bmp}, como o recortar() do retratos.py, ou None se a imagem nao e de um dos seis (ai vale o recorte de la).
Uso: python3 retratos_da_equipe.py --saida PASTA       escreve os 18 .bmp
     python3 retratos_da_equipe.py --conferir PASTA    os 18 de um override: formato, medida, rosto inteiro, centrado e grande, sem distorcao, pontos certos
     python3 retratos_da_equipe.py --folha ARQ.png --antes PASTA    antes e depois, como cada tela mostra
     --originais PASTA    onde estao os BASE.jpg (padrao: ~/Projetos-locais/retratos-equipe, fora do git)
Saida 0 = certo; 1 = reprovou; 2 = falta dado
"""
import argparse
import hashlib
import io
import struct
import sys
from pathlib import Path
from typing import NamedTuple

from PIL import Image, ImageChops, ImageDraw, ImageStat

TAMANHOS = {"S": (54, 84), "M": (169, 266), "L": (210, 330)}
BARRA = (47, 51)  # a caixa em que a barra desenha o S inteiro, na foto de 1280x720
MOSTRA = {**TAMANHOS, "S": BARRA}  # a proporcao em que cada um aparece na tela
ORIGINAIS = Path.home() / "Projetos-locais/retratos-equipe"


class Dele(NamedTuple):
    bmp: str  # digital dos pontos do .bmp que ele usa hoje: diz de quem e a imagem
    jpg: str  # digital do arquivo .jpg
    tamanho: tuple  # do .jpg
    rosto: tuple  # esquerda, cima, direita, baixo no .jpg
    topo: int  # onde o L comeca: sobra altura, e o que sai sai mais de baixo


ROSTOS = {
    "BLADE": Dele("4b1fceafbdfa7140", "033efe0bd06e66d6", (1024, 1792), (341, 438, 614, 916), 154),
    "TOTEM": Dele("d5af3949a0e91cb1", "1ea1a6d5764010da", (914, 1600), (292, 194, 731, 887), 41),
    "SHADO": Dele("b406670866feba3d", "ac39d419440bf026", (914, 1600), (270, 427, 653, 873), 41),
    "PRIES": Dele("424f60ed50405c4a", "57782aa411383dc1", (914, 1600), (326, 388, 614, 853), 41),
    "SORCE": Dele("c601b59d46fc3f7b", "b9957773d4747644", (914, 1600), (248, 368, 557, 790), 41),
    "BERSE": Dele("d5be5d5199e0a86c", "dbc6747585d367fd", (1021, 1600), (476, 368, 807, 902), 0),
}
ALTURA_NO_S = 0.62  # quanto do quadro pequeno o rosto ocupa
ALTURA_DO_M = 0.80  # quanto da altura da imagem o quadro medio pega
CENTRO_NO_M = 0.40  # a que altura do quadro medio fica o meio do rosto
MINIMO = {"S": 0.55, "M": 0.30, "L": 0.25}  # altura do rosto no quadro
FORA_DO_CENTRO = {"S": 0.07, "M": 0.05, "L": 0.20}  # para os lados, em larguras do quadro; no S, a TOTEM usa a largura toda da imagem e fica a 6%; o L e quase a imagem dele, nao se mexe


def digital(im):
    return hashlib.sha256(im.convert("RGB").tobytes()).hexdigest()[:16]


def janela(q, t, mostra=None):
    """(esquerda, cima, direita, baixo) no .jpg de q, na proporcao em que o tamanho t aparece na tela e sempre dentro da imagem"""
    (w, h), (W, H), r = mostra or MOSTRA[t], q.tamanho, q.rosto
    x, y = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    ch = min({"S": (r[3] - r[1]) / ALTURA_NO_S, "M": H * ALTURA_DO_M, "L": H}[t], H, W * h / w)
    cw = ch * w / h
    if t == "L":
        x, y = W / 2, q.topo + ch / 2
    elif t == "M":
        y += ch * (0.5 - CENTRO_NO_M)
    e, c = min(max(x - cw / 2, 0), W - cw), min(max(y - ch / 2, 0), H - ch)
    return e, c, e + cw, c + ch


def desenhar(im, q, t):
    return im.resize(TAMANHOS[t], Image.LANCZOS, box=janela(q, t))


def bmp(im):
    b = io.BytesIO()
    im.save(b, "BMP")
    return b.getvalue()


def abrir(n, pasta):
    """a imagem grande de n; ValueError se falta ou se nao e a que teve o rosto marcado"""
    p = Path(pasta) / f"{n}.jpg"
    if not p.is_file():
        raise ValueError(f"falta {p}")
    b = p.read_bytes()
    if hashlib.sha256(b).hexdigest()[:16] != ROSTOS[n].jpg:
        raise ValueError(f"{p} nao e a imagem conhecida: trocou? a caixa do rosto tem de ser marcada de novo")
    return Image.open(io.BytesIO(b)).convert("RGB")


def recortar(imagem, pasta=None):
    """{S, M, L: bmp} de um dos seis, ou None. E um dos seis e falta o .jpg: ValueError, nunca o recorte velho calado"""
    d = digital(Image.open(io.BytesIO(imagem)))
    n = next((n for n, q in ROSTOS.items() if q.bmp == d), None)
    if not n:
        return None
    im = abrir(n, pasta or ORIGINAIS)
    return {t: bmp(desenhar(im, ROSTOS[n], t)) for t in TAMANHOS}


def formato(b, t):
    """[defeitos] do arquivo: o motor le BMP de 24 bits, sem compressao, de baixo para cima"""
    if len(b) < 54 or b[:2] != b"BM":
        return ["nao e BMP"]
    ini, cab, w, h, planos, bits, comp = struct.unpack_from("<IIiiHHI", b, 10)
    ruim = [] if (w, h) == TAMANHOS[t] else [f"medida {w}x{h}, o certo e {TAMANHOS[t][0]}x{TAMANHOS[t][1]}"]
    if (cab, planos, bits, comp) != (40, 1, 24, 0):
        ruim.append(f"cabecalho {cab}, {planos} plano, {bits} bits, compressao {comp}: o certo e 40, 1, 24, 0")
    if len(b) < ini + (w * 3 + 3) // 4 * 4 * abs(h):
        ruim.append("arquivo cortado")
    return ruim


def enquadramento(q, t):
    """[defeitos] de onde o rosto cai no quadro, em fracoes do quadro"""
    r, (e, c, d, b) = q.rosto, janela(q, t)
    w, h = d - e, b - c
    ruim = []
    if r[0] < e or r[1] < c or r[2] > d or r[3] > b:
        ruim.append("rosto cortado")
    if (alt := (r[3] - r[1]) / h) < MINIMO[t]:
        ruim.append(f"rosto com {alt:.0%} do quadro, o minimo e {MINIMO[t]:.0%}")
    if (fora := abs((r[0] + r[2]) / 2 - (e + d) / 2) / w) > FORA_DO_CENTRO[t]:
        ruim.append(f"rosto {fora:.0%} fora do centro")
    if abs(w / h * MOSTRA[t][1] / MOSTRA[t][0] - 1) > 1e-6:
        ruim.append("proporcao errada: aparece deformado")
    return ruim


def igual(a, b):
    """o mesmo desenho, com folga para outra versao do leitor de JPEG"""
    return max(ImageStat.Stat(ImageChops.difference(a, b)).mean) < 1


def conferir(ims, pasta):
    arqs = {p.name.upper(): p for p in pasta.iterdir()}
    ruim = []
    for n, im in ims.items():
        for t in TAMANHOS:
            nome = f"{n}{t}.BMP"
            if nome not in arqs:
                ruim.append(f"{nome}: falta")
                continue
            b = arqs[nome].read_bytes()
            d = formato(b, t) or ([] if igual(Image.open(io.BytesIO(b)).convert("RGB"), desenhar(im, ROSTOS[n], t)) else ["nao e o recorte certo"])
            ruim += [f"{nome}: {x}" for x in d + enquadramento(ROSTOS[n], t)]
    return ruim


def folha(ims, antes, arq):
    """uma linha por pessoa: a barra (3 vezes maior) hoje, com o S novo e na opcao da caixa estreita; o M e o L de hoje e os novos"""
    achar = {p.name.upper(): p for p in antes.iterdir()}
    barra3, estreita = tuple(3 * v for v in BARRA), (99, 153)  # 38x59 no menu = 33x51 na foto
    col = [("barra HOJE", 141), ("barra NOVA", 141), ("opcao: caixa estreita", 141), ("M hoje", 169), ("M novo", 169), ("L hoje", 210), ("L novo", 210)]
    f = Image.new("RGB", (10 + sum(w + 12 for _, w in col), 24 + 342 * len(ims)), (30, 30, 30))
    d = ImageDraw.Draw(f)
    for i, (n, im) in enumerate(ims.items()):
        q, y, x = ROSTOS[n], 24 + 342 * i, 10
        velho = {t: Image.open(achar[f"{n}{t}.BMP"]).convert("RGB") for t in "ML"}
        na_barra = lambda a: a.resize(BARRA, Image.BICUBIC).resize(barra3, Image.BICUBIC)  # noqa: E731
        sem_esticar = im.resize(TAMANHOS["S"], Image.LANCZOS, box=janela(q, "S", TAMANHOS["S"]))
        quadros = [na_barra(velho["M"]), na_barra(desenhar(im, q, "S")), sem_esticar.resize((33, 51), Image.BICUBIC).resize(estreita, Image.BICUBIC),
                   velho["M"], desenhar(im, q, "M"), velho["L"], desenhar(im, q, "L")]
        for (nome, w), a in zip(col, quadros):
            if not i:
                d.text((x, 6), nome, fill="white")
            f.paste(a, (x, y))
            x += w + 12
    f.save(arq)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--originais", type=Path, default=ORIGINAIS)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--saida", type=Path)
    g.add_argument("--conferir", type=Path)
    g.add_argument("--folha", type=Path)
    ap.add_argument("--antes", type=Path)
    a = ap.parse_args(argv)
    if a.folha and not a.antes:
        ap.error("--folha pede --antes")
    try:
        ims = {n: abrir(n, a.originais) for n in ROSTOS}
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2
    if a.saida:
        a.saida.mkdir(parents=True, exist_ok=True)
        for n, im in ims.items():
            for t in TAMANHOS:
                (a.saida / f"{n}{t}.bmp").write_bytes(bmp(desenhar(im, ROSTOS[n], t)))
        print(f"{len(ims) * len(TAMANHOS)} retratos em {a.saida}")
        return 0
    if a.folha:
        folha(ims, a.antes, a.folha)
        print(a.folha)
        return 0
    if not a.conferir.is_dir():
        print(f"{a.conferir}: nao e pasta", file=sys.stderr)
        return 2
    ruim = conferir(ims, a.conferir)
    print(*(ruim or [f"CERTO: {len(ims) * len(TAMANHOS)} retratos, formato, medida, rosto inteiro, centrado e no tamanho"]), sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
