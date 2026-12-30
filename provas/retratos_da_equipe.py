#!/usr/bin/env python3
"""retratos_da_equipe.py - P373 da EET: os tres retratos de cada um dos seis, cada tamanho com o seu enquadramento (parise-linux, 30/12/2026)

L (210x330) = a imagem da biografia, igual ponto por ponto. M (169x266) = busto, recorte sem ampliar nem reduzir. S (54x84) = o rosto enche o quadro.
A caixa do rosto (testa ao queixo, bochecha a bochecha) foi marcada a olho e vale so para aquela imagem: a tabela e pela digital dos pontos. Trocou a imagem, a digital nao bate e o programa recusa.
Quem usa: retratos_da_equipe.recortar(bytes) devolve {S, M, L: bmp}, como o recortar() do retratos.py, ou None se a imagem nao e de um dos seis (ai vale o recorte de la).
Uso: python3 retratos_da_equipe.py ORIGEM --saida PASTA       escreve os 18 .bmp (ORIGEM = a pasta portraits dele)
     python3 retratos_da_equipe.py ORIGEM --conferir PASTA    os 18 de um override: formato, medida, rosto inteiro, centrado e grande, sem distorcao, pontos certos
     python3 retratos_da_equipe.py ORIGEM --folha ARQ.png [--antes PASTA]    antes e depois, 6 x 3, com a caixa do rosto conferida a olho
Saida 0 = certo; 1 = reprovou; 2 = falta dado
"""
import argparse
import hashlib
import io
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

TAMANHOS = {"S": (54, 84), "M": (169, 266), "L": (210, 330)}
ORIGINAL = TAMANHOS["L"]
# base do nome no jogo: (digital dos pontos, caixa do rosto na imagem de 210x330: esquerda, cima, direita, baixo)
ROSTOS = {
    "BLADE": ("4b1fceafbdfa7140", (70, 56, 126, 156)),
    "TOTEM": ("d5af3949a0e91cb1", (67, 40, 168, 183)),
    "SHADO": ("b406670866feba3d", (62, 88, 150, 180)),
    "PRIES": ("424f60ed50405c4a", (75, 80, 141, 176)),
    "SORCE": ("c601b59d46fc3f7b", (57, 76, 128, 163)),
    "BERSE": ("d5be5d5199e0a86c", (98, 76, 166, 186)),
}
ALTURA_NO_S = 0.62  # quanto do quadro pequeno o rosto ocupa
CENTRO_NO_M = 0.40  # a que altura do quadro medio fica o meio do rosto
MINIMO = {"S": 0.55, "M": 0.30, "L": 0.25}  # altura do rosto no quadro
FORA_DO_CENTRO = {"S": 0.03, "M": 0.05, "L": 0.20}  # para os lados, em larguras do quadro; o L e a imagem dele, nao se mexe


def digital(im):
    return hashlib.sha256(im.convert("RGB").tobytes()).hexdigest()[:16]


def janela(rosto, t):
    """(esquerda, cima, direita, baixo) na imagem original, na proporcao exata do tamanho t e sempre dentro dela"""
    (w, h), (W, H) = TAMANHOS[t], ORIGINAL
    if t == "L":
        return 0, 0, W, H
    x, y = (rosto[0] + rosto[2]) / 2, (rosto[1] + rosto[3]) / 2
    ch = min((rosto[3] - rosto[1]) / ALTURA_NO_S, H, W * h / w) if t == "S" else h
    cw = ch * w / h
    e, c = min(max(x - cw / 2, 0), W - cw), min(max(y - ch * (0.5 if t == "S" else CENTRO_NO_M), 0), H - ch)
    if t == "M":  # em ponto inteiro: copia, nao mistura
        e, c = round(e), round(c)
    return e, c, e + cw, c + ch


def desenhar(im, rosto, t):
    b = janela(rosto, t)
    if t != "S":
        return im.crop(tuple(map(int, b)))
    return im.resize(TAMANHOS[t], Image.LANCZOS, box=b)


def bmp(im):
    b = io.BytesIO()
    im.save(b, "BMP")
    return b.getvalue()


def de_quem(im):
    return next((n for n, (d, _) in ROSTOS.items() if im.size == ORIGINAL and d == digital(im)), None)


def recortar(imagem):
    """{S, M, L: bmp} de um dos seis, ou None"""
    im = Image.open(io.BytesIO(imagem)).convert("RGB")
    n = de_quem(im)
    return {t: bmp(desenhar(im, ROSTOS[n][1], t)) for t in TAMANHOS} if n else None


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


def enquadramento(rosto, t):
    """[defeitos] de onde o rosto cai no quadro, em fracoes do quadro"""
    e, c, d, b = janela(rosto, t)
    w, h = d - e, b - c
    ruim = []
    if rosto[0] < e or rosto[1] < c or rosto[2] > d or rosto[3] > b:
        ruim.append("rosto cortado")
    if (alt := (rosto[3] - rosto[1]) / h) < MINIMO[t]:
        ruim.append(f"rosto com {alt:.0%} do quadro, o minimo e {MINIMO[t]:.0%}")
    if (fora := abs((rosto[0] + rosto[2]) / 2 - (e + d) / 2) / w) > FORA_DO_CENTRO[t]:
        ruim.append(f"rosto {fora:.0%} fora do centro")
    if abs(w / h * TAMANHOS[t][1] / TAMANHOS[t][0] - 1) > 1e-6:
        ruim.append("proporcao errada: distorce")
    return ruim


def originais(pasta):
    """{base: imagem} achadas pela digital, seja qual for o nome do arquivo"""
    out = {}
    for p in sorted(pasta.iterdir()):
        if p.suffix.lower() in (".bmp", ".png"):
            im = Image.open(p).convert("RGB")
            if n := de_quem(im):
                out[n] = im
    return out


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
            d = formato(b, t) or ([] if Image.open(io.BytesIO(b)).convert("RGB").tobytes() == desenhar(im, ROSTOS[n][1], t).tobytes() else ["nao e o recorte certo"])
            ruim += [f"{nome}: {x}" for x in d + enquadramento(ROSTOS[n][1], t)]
    return ruim


def folha(ims, antes, arq):
    """uma linha por pessoa: a imagem com as janelas marcadas; S, M e L de antes; S, M e L de agora. O S ampliado 3 vezes, para ver"""
    mostra = {"S": (162, 252), "M": TAMANHOS["M"], "L": TAMANHOS["L"]}
    larg = 230 + 2 * (sum(w for w, _ in mostra.values()) + 54 + 60)
    f = Image.new("RGB", (larg, 24 + 345 * len(ims)), (30, 30, 30))
    q = ImageDraw.Draw(f)
    meio = 230 + (larg - 230) // 2
    for x, s in ((5, "original (vermelho: rosto; azul: S; verde: M)"), (230 if antes else meio, "ANTES: S real, S 3x, M, L" if antes else ""), (meio, "AGORA: S real, S 3x, M, L")):
        q.text((x, 6), s, fill="white")
    for i, (n, im) in enumerate(ims.items()):
        y, r = 24 + 345 * i, ROSTOS[n][1]
        m = im.copy()
        qm = ImageDraw.Draw(m)
        for b, cor in ((r, "red"), (janela(r, "S"), "cyan"), (janela(r, "M"), "lime")):
            qm.rectangle((b[0], b[1], b[2] - 1, b[3] - 1), outline=cor)
        f.paste(m, (5, y))
        achar = {p.name.upper(): p for p in antes.iterdir()} if antes else {}
        lados = [(meio, {t: desenhar(im, r, t) for t in TAMANHOS})]
        if antes:
            lados.append((230, {t: Image.open(achar[f"{n}{t}.BMP"]).convert("RGB") for t in TAMANHOS}))
        for x, tres in lados:
            f.paste(tres["S"], (x, y))
            x += 64
            for t in TAMANHOS:
                f.paste(tres[t].resize(mostra[t], Image.BICUBIC) if tres[t].size != mostra[t] else tres[t], (x, y))
                x += mostra[t][0] + 10
    f.save(arq)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("origem", type=Path)
    q = ap.add_mutually_exclusive_group(required=True)
    q.add_argument("--saida", type=Path)
    q.add_argument("--conferir", type=Path)
    q.add_argument("--folha", type=Path)
    ap.add_argument("--antes", type=Path)
    a = ap.parse_args(argv)
    ims = originais(a.origem) if a.origem.is_dir() else {}
    if falta := [n for n in ROSTOS if n not in ims]:
        print(f"sem a imagem original de {falta} em {a.origem}: trocou? a caixa do rosto tem de ser marcada de novo", file=sys.stderr)
        return 2
    ims = {n: ims[n] for n in ROSTOS}
    if a.saida:
        a.saida.mkdir(parents=True, exist_ok=True)
        for n, im in ims.items():
            for t in TAMANHOS:
                (a.saida / f"{n}{t}.bmp").write_bytes(bmp(desenhar(im, ROSTOS[n][1], t)))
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
