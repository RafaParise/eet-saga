#!/usr/bin/env python3
"""estocada_antiga.py - P118/P126 da EET: a estocada (A5) que machado, maça, clava, martelo, estrela da manhã e mangual não têm nos corpos antigos do BG1.

Nada é desenhado: para cada quadro do WP?S1A5 acha, na MESMA espada, o quadro de A1 ou A3 com a mesma forma (posição e ângulo da lâmina). O quadro de mesma
direção e mesmo tempo da outra arma está na mesma pose; ele entra ali, deslocado o que a espada se deslocou.
Lê o jogo e escreve só na pasta dada (fora do git: é arte do jogo comprado).
Uso: python3 estocada_antiga.py JOGO SAIDA [--letras AX MC ...] [--folha PNG]     Saída 0 = gerou e todo encaixe >= 0,45 de média; 1 = algum ficou abaixo; 2 = uso errado"""
import argparse
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.append(str(Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas"))  # no fim: lá há cópias destes geradores, e a daqui é a mais nova
ALTURAS, REF = ("WPL", "WPM", "WPS"), "S1"
LETRAS = ("AX", "CL", "MC", "MS", "M2", "WH", "FL", "F0", "F1", "F3")
MINIMO = 0.45


class Bam:
    """BAM V1 na memória: quadros como (índices, cx, cy), ciclos como listas de quadros."""

    def __init__(self, d):
        if d[:4] == b"BAMC":
            d = zlib.decompress(d[12:])
        if d[:8] != b"BAM V1  ":
            raise ValueError("não é BAM V1")
        nf, nc, self.transp = struct.unpack_from("<HBB", d, 8)
        of, op, ol = struct.unpack_from("<III", d, 12)
        self.paleta = d[op:op + 1024]
        self.quadros = []
        for k in range(nf):
            w, h, cx, cy, o = struct.unpack_from("<HHhhI", d, of + 12 * k)
            self.quadros.append((self._pixels(d, o & 0x7FFFFFFF, w, h, not o >> 31), cx, cy))
        ciclos = [struct.unpack_from("<HH", d, of + 12 * nf + 4 * k) for k in range(nc)]
        fim = max((a + n for n, a in ciclos), default=0)
        tab = struct.unpack_from(f"<{fim}H", d, ol)
        self.ciclos = [[tab[a + i] for i in range(n)] for n, a in ciclos]

    def _pixels(self, d, o, w, h, comprimido):
        if not comprimido:
            return np.frombuffer(d, np.uint8, w * h, o).reshape(h, w)
        s = bytearray()
        while len(s) < w * h:
            b = d[o]
            o += 1
            if b == self.transp:
                s += bytes([b]) * (d[o] + 1)
                o += 1
            else:
                s.append(b)
        return np.frombuffer(bytes(s[:w * h]), np.uint8).reshape(h, w)

    def pontos(self, k):
        """(ys, xs, índices) dos pixels desenhados, medidos do ponto de apoio do corpo"""
        if k >= len(self.quadros):
            return np.empty(0, int), np.empty(0, int), np.empty(0, np.uint8)
        q, cx, cy = self.quadros[k]
        y, x = np.nonzero((q != self.transp) & (q > 1))  # 0 = fundo, 1 = sombra
        return y - cy, x - cx, q[y, x]


def escrever(quadros, ciclos, paleta, transp):
    tab = [k for c in ciclos for k in c]
    of = 24
    op = of + 12 * len(quadros) + 4 * len(ciclos)
    ol = op + 1024
    od = ol + 2 * len(tab)
    fr = cy_ = b""
    dados, a = b"", 0
    for q, cx, cy in quadros:
        fr += struct.pack("<HHhhI", q.shape[1], q.shape[0], cx, cy, (od + len(dados)) | 0x80000000)
        dados += q.tobytes()
    for c in ciclos:
        cy_ += struct.pack("<HH", len(c), a)
        a += len(c)
    return b"BAM V1  " + struct.pack("<HBBIII", len(quadros), len(ciclos), transp, of, op, ol) + fr + cy_ + paleta + struct.pack(f"<{len(tab)}H", *tab) + dados


def mapa(ys, xs, lado=160):
    m = np.zeros((lado, lado), bool)
    m[(ys + lado // 2).clip(0, lado - 1), (xs + lado // 2).clip(0, lado - 1)] = True
    return m


def engorda(m):
    g = m.copy()
    for s, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        g |= np.roll(m, (s, e), (0, 1))
    return g


def lamina(p):
    """Na paleta das espadas antigas a lâmina usa as cores 64 a 75; o resto é punho e guarda."""
    return (p[2] >= 64) & (p[2] <= 75)


def encaixe(a, b, folga=3):
    """(quanto as duas espadas coincidem, dy, dx): o deslocamento que leva b até a. Lâmina só conta sobre lâmina, e punho sobre punho: pela
    forma sozinha, metade das poses vinha de ponta-cabeça (25/12/2026). Tolera 1 pixel: a lâmina tem 2 de largura."""
    if not len(a[0]) or not len(b[0]):
        return 0.0, 0, 0
    dy0, dx0 = round(a[0].mean() - b[0].mean()), round(a[1].mean() - b[1].mean())
    la, lb = lamina(a), lamina(b)
    fina, punho = mapa(a[0][la], a[1][la]), mapa(a[0][~la], a[1][~la])
    ma, pa, tem_punho = engorda(fina), engorda(punho), (~la).sum() >= 2 and (~lb).sum() >= 2
    melhor = (0.0, 0, 0)
    for dy in range(dy0 - folga, dy0 + folga + 1):
        for dx in range(dx0 - folga, dx0 + folga + 1):
            lam, pun = mapa(b[0][lb] + dy, b[1][lb] + dx), mapa(b[0][~lb] + dy, b[1][~lb] + dx)
            no_punho = (pun & pa).sum()
            v = min(2 * ((lam & ma).sum() + no_punho) / (len(a[0]) + len(b[0])), 1)
            if tem_punho and no_punho < 0.3 * (~lb).sum():
                v *= 0.5  # a lâmina coincide, mas a mão está na outra ponta
            v += 0.01 * ((lam & fina).sum() + (pun & punho).sum()) / len(b[0])  # empate da tolerância: vence o pixel exato
            if v > melhor[0]:
                melhor = (float(v), dy, dx)
    return min(melhor[0], 1.0), melhor[1], melhor[2]


def poses(ler, altura, letras):
    """[(movimento, ciclo, tempo)] dos quadros de A1 e A3 em que a espada aparece"""
    r, vistos = [], set()
    for mov in ("A1", "A3", "A1E", "A3E"):
        b = ler(f"{altura}{REF}{mov}")
        for c, seq in enumerate(b.ciclos[:8] if b else ()):
            for t, k in enumerate(seq):
                p = b.pontos(k)
                if len(p[0]) >= 4 and (mov, k) not in vistos:
                    vistos.add((mov, k))
                    r.append((mov, c, t, p))
    return r


def gerar(ler, altura, letras):
    """{nome: (bytes, encaixe médio, pior)} dos A5 e A5E que faltam"""
    saida, todas = {}, poses(ler, altura, letras)
    for mov in ("A5", "A5E"):
        base = ler(f"{altura}{REF}{mov}")
        # os quadros que algum ciclo mostra; cada um com a direção em que aparece
        direcao = {}
        for c, seq in enumerate(base.ciclos):
            for k in seq:
                direcao.setdefault(k, c)
        ordem = {}
        for k, c in direcao.items():
            alvo = base.pontos(k)
            notas = []
            for m, cc, t, p in todas if len(alvo[0]) else ():
                if abs(len(p[0]) - len(alvo[0])) > 0.6 * max(len(p[0]), len(alvo[0])):
                    continue
                v, dy, dx = encaixe(alvo, p)
                notas.append((v + (0.05 if cc == c and m.endswith("E") == mov.endswith("E") else 0), v, m, cc, t, dy, dx))
            ordem[k] = sorted(notas, reverse=True)
        for w in letras:
            armas = {m: ler(f"{altura}{w}{m}") for m in ("A1", "A3", "A1E", "A3E")}
            armas = {m: b for m, b in armas.items() if b}
            if "A1" not in armas or ler(f"{altura}{w}{mov}"):
                continue
            pal = armas["A1"]
            quadros, notas = [], []
            for k in range(len(base.quadros)):
                novo = (np.full((1, 1), pal.transp, np.uint8), 0, 0)
                for _n, v, m, cc, t, dy, dx in ordem.get(k, ()):
                    b = armas.get(m)
                    if not b or b.paleta != pal.paleta or cc >= len(b.ciclos) or t >= len(b.ciclos[cc]):
                        continue
                    ys, xs, ind = b.pontos(b.ciclos[cc][t])
                    if len(ys) < 4:
                        continue
                    ys, xs = ys + dy, xs + dx
                    q = np.full((ys.max() - ys.min() + 1, xs.max() - xs.min() + 1), pal.transp, np.uint8)
                    q[ys - ys.min(), xs - xs.min()] = ind
                    novo = (q, -int(xs.min()), -int(ys.min()))
                    notas.append(v)
                    break
                else:
                    if ordem.get(k):
                        notas.append(0.0)
                quadros.append(novo)
            saida[f"{altura}{w}{mov}"] = (escrever(quadros, base.ciclos, pal.paleta, pal.transp), float(np.mean(notas or [0])), min(notas or [0]))
    return saida


def leitor(jogo):
    from lojas_itens import Leitor
    l, guarda = Leitor(jogo), {}
    nomes = {x.upper() for x in l.nomes("bam")}

    def ler(n):
        if n not in guarda:
            guarda[n] = Bam(l.ler(n.lower(), "bam")) if n in nomes else None
        return guarda[n]
    return ler


def folha(ler, feitos, png, corpos):
    """Cada linha: o corpo com a espada (como é) e com cada arma nova, no mesmo quadro."""
    from PIL import Image
    lado, z = 72, 3
    letras = sorted({n[3:5] for n in feitos})
    linhas = [(h, c, t) for h in corpos for c in (0, 2, 4) for t in (3, 6, 8)]
    im = Image.new("RGB", ((len(letras) + 1) * lado, len(linhas) * lado), (90, 110, 90))
    px = im.load()

    def por(b, k, x0, y0):
        ys, xs, ind = b.pontos(k)
        for y, x, i in zip(ys.tolist(), xs.tolist(), ind.tolist()):
            X, Y = x0 + lado // 2 + int(x), y0 + lado - 14 + int(y)
            if x0 <= X < x0 + lado and y0 <= Y < y0 + lado:
                px[X, Y] = (b.paleta[4 * i + 2], b.paleta[4 * i + 1], b.paleta[4 * i])
    for li, (h, c, t) in enumerate(linhas):
        corpo = ler(f"{corpos[h]}A5")
        for co, w in enumerate([REF, *letras]):
            arma = ler(f"{h}{REF}A5") if w == REF else (Bam(feitos[f"{h}{w}A5"][0]) if f"{h}{w}A5" in feitos else None)
            if corpo and t < len(corpo.ciclos[c]):
                por(corpo, corpo.ciclos[c][t], co * lado, li * lado)
            if arma and t < len(arma.ciclos[c]):
                por(arma, arma.ciclos[c][t], co * lado, li * lado)
    im.resize((im.width * z, im.height * z), Image.NEAREST).save(png)


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("jogo", type=Path)
    ap.add_argument("saida", type=Path)
    ap.add_argument("--letras", nargs="+", default=LETRAS)
    ap.add_argument("--folha", type=Path)
    ap.add_argument("--corpos", nargs="+", default=["WPL=CHMB1", "WPS=CDMB1"], help="ALTURA=corpo, para a folha")
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        ap.error("o jogo não tem chitin.key")
    ler, feitos = leitor(a.jogo), {}
    for h in ALTURAS:
        feitos |= gerar(ler, h, a.letras)
    a.saida.mkdir(parents=True, exist_ok=True)
    for n, (d, _m, _p) in feitos.items():
        (a.saida / f"{n}.BAM").write_bytes(d)
    ruins = []
    for n, (_d, m, p) in sorted(feitos.items()):
        print(f"{n:9} encaixe médio {m:.2f}, pior {p:.2f}")
        ruins += [n] * (m < MINIMO)
    print(f"{len(feitos)} arquivos em {a.saida}; {len(ruins)} abaixo de {MINIMO}: {ruins}")
    if a.folha:
        folha(ler, feitos, a.folha, dict(x.split("=") for x in a.corpos))
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
