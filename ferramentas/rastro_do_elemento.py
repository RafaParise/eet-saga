#!/usr/bin/env python3
"""rastro_do_elemento.py - P346: as figuras que ficam no ar atras da arma, da flecha ou da pedra com dano de elemento (docs/GESTOS.md, "Rastro do elemento").

O motor tem lugar proprio para isto: a cada passo do projetil ele solta uma figura curta e parada no caminho. A gestos.so escolhe qual, pelo dano que o projetil leva.
Cada elemento tem tres figuras, trocadas a cada passo, para o rastro nao parecer carimbo. Tudo desenhado aqui; do jogo so sai o molde do .vvc (SPCHLGT1, o rastro do Relampago em Cadeia).
Uso: python3 ferramentas/rastro_do_elemento.py montar JOGO SAIDA      grava SAIDA/uvrs<elemento><a, b, c>.bam e .vvc
     python3 ferramentas/rastro_do_elemento.py folha ARQ.png          a folha dos seis, quadro a quadro
     python3 ferramentas/rastro_do_elemento.py armas JOGO             100% das armas e municoes com dano de elemento, de perto e de longe; saida 0 = nenhuma sem rastro
     python3 ferramentas/rastro_do_elemento.py conferir JOGO          saida 0 = as 18 figuras estao no jogo e a gestos.c pede exatamente estas
"""
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brilho_elemental import abrir, gravar  # noqa: E402

LADO, QUADROS, ESC, MOLDE = 44, 9, 4, "spchlgt1"
FONTE = Path(__file__).resolve().parent / "gestos" / "gestos.c"
# a rampa de cor, do escuro ao claro; o motor soma a luz
CORES = {"fg": ((0, 0, 0), (120, 16, 0), (235, 75, 0), (255, 165, 30), (255, 235, 140)), "fr": ((0, 0, 0), (10, 50, 110), (60, 140, 220), (160, 220, 255), (240, 252, 255)),
         "ra": ((0, 0, 0), (20, 20, 130), (70, 90, 255), (160, 180, 255), (250, 250, 255)), "ac": ((0, 0, 0), (10, 70, 0), (50, 170, 10), (140, 240, 40), (225, 255, 150)),
         "ve": ((0, 0, 0), (70, 60, 0), (150, 135, 10), (215, 205, 50), (250, 245, 150)), "ma": ((0, 0, 0), (60, 0, 100), (150, 40, 220), (215, 120, 255), (250, 225, 255))}
COMUNS = (0, 0x10, 0x80, 0x100, 0x800)  # esmagar, perfurar, projetil, cortar, atordoar
TIPO = {1: 5, 2: 9, 0x400: 9, 4: 2, 8: 12, 0x200: 12, 0x20: 4, 0x40: 6}  # o mesmo que cor_do_elemento na gestos.c
NOMES = {"fg": "fogo", "fr": "frio", "ra": "raio", "ac": "ácido", "ve": "veneno", "ma": "magia"}


def bola(c, x, y, rx, ry=None, f=1.0):
    """soma uma mancha macia no campo"""
    yy, xx = np.mgrid[:c.shape[0], :c.shape[1]]
    c += f * np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / (ry or rx)) ** 2))


def risco(c, a, b, grosso, f=1.0):
    n = max(2, int(np.hypot(b[0] - a[0], b[1] - a[1])))
    m = np.zeros_like(c)
    yy, xx = np.mgrid[:c.shape[0], :c.shape[1]]
    for t in np.linspace(0, 1, n):
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        np.maximum(m, np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / grosso ** 2), out=m)
    c += f * m


def campo(e, v, k):
    """a luz (0 a 1) do quadro k da figura v do elemento e"""
    r, n = np.random.default_rng([346, sorted(CORES).index(e), v]), LADO * ESC
    c, m, t, u = np.zeros((n, n)), n / 2, k / (QUADROS - 1), n / LADO  # u = um ponto da tela
    fim = 1 - t
    if e == "fg":  # lingua que sobe, afina e se parte em brasas
        for x, w, s in r.uniform(-1, 1, (6, 3)):
            bola(c, m + (4 * x + 3 * w * t) * u, m + (3 * s - 9 * t * (1.2 + w)) * u, (4.6 - 2.8 * t) * u, (6.5 - 3 * t) * u, 0.3 * fim ** 0.6)
        for x, w, s in r.uniform(-1, 1, (5, 3)):
            bola(c, m + (7 * x + 4 * s * t) * u, m + (4 * w - 15 * t) * u, 1.0 * u, None, fim)
    elif e == "fr":  # nevoa que desce e tres estrelas de gelo que giram
        for x, w, s in r.uniform(-1, 1, (4, 3)):
            bola(c, m + 6 * x * u, m + (3 * w + 5 * t) * u, (5 + 2.5 * t) * u, (3.4 + t) * u, 0.3 * fim)
        for i, (x, w, s) in enumerate(r.uniform(-1, 1, (3, 3))):
            px, py, g = m + (9 * x) * u, m + (6 * w + 8 * t) * u, s * 3 + t * 1.5
            for a in range(3):
                d = np.array([np.cos(g + a * np.pi / 3), np.sin(g + a * np.pi / 3)]) * (4.6 - 1.6 * t - i * 0.7) * u
                risco(c, (px - d[0], py - d[1]), (px + d[0], py + d[1]), 0.75 * u, fim ** 0.6)
    elif e == "ra":  # descarga quebrada: o caminho muda a cada quadro e falha
        q = np.random.default_rng([346, 7, v, k])
        for g in range(2 if k < 6 else 1):
            a = q.uniform(0, 2 * np.pi)
            p = np.array([m, m]) - 10 * u * np.array([np.cos(a), np.sin(a)])
            for _ in range(5):
                b = p + 4.4 * u * np.array([np.cos(a), np.sin(a)]) + q.uniform(-3.4, 3.4, 2) * u
                risco(c, p, b, 1.0 * u, (1 - 0.35 * g) * fim ** 0.5)
                risco(c, p, b, 3.0 * u, 0.28 * fim)
                p = b
    elif e == "ac":  # gotas que engrossam, caem esticadas e respingam
        for x, w, s in r.uniform(-1, 1, (6, 3)):
            q = 14 * t * t * (1.1 + 0.5 * w)
            bola(c, m + 11 * x * u, m + (6 * s + q) * u, (2.3 - 0.8 * t) * u, (2.5 + 2.6 * t) * u, 0.95 * fim ** 0.5)
        bola(c, m, m + 2 * u, 7 * u, 4 * u, 0.3 * fim)
    elif e == "ve":  # fumaca com bolhas ocas que incham
        for x, w, s in r.uniform(-1, 1, (4, 3)):
            bola(c, m + 6 * x * u, m + (4 * w - 5 * t) * u, (4.5 + 2.5 * t) * u, None, 0.3 * fim)
        yy, xx = np.mgrid[:n, :n]
        for x, w, s in r.uniform(-1, 1, (4, 3)):
            d = np.hypot(xx - m - 8 * x * u, yy - m - (5 * w - 9 * t) * u)
            c += 0.8 * fim ** 0.5 * np.exp(-((d - (1.8 + 2 * t + s * 0.6) * u) / (0.8 * u)) ** 2)
    else:  # magia: clarao que se abre em anel, com estrelas de quatro pontas
        yy, xx = np.mgrid[:n, :n]
        d = np.hypot(xx - m, yy - m)
        c += 0.55 * fim * np.exp(-((d - (2 + 9 * t) * u) / (1.6 * u)) ** 2)
        bola(c, m, m, (5 - 3 * t) * u, None, 0.7 * fim ** 1.5)
        for x, w, s in r.uniform(-1, 1, (4, 3)):
            px, py, a = m + (6 + 5 * t) * x * u, m + (6 + 5 * t) * w * u, (3.8 + s) * fim ** 0.5 * u
            risco(c, (px - a, py), (px + a, py), 0.7 * u, fim ** 0.6)
            risco(c, (px, py - a), (px, py + a), 0.7 * u, fim ** 0.6)
    return c.clip(0, 1).reshape(LADO, ESC, LADO, ESC).mean((1, 3))


def figura(e, v):
    p = np.linspace(0, 1, 5)
    return [(np.stack([np.interp((campo(e, v, k) * 0.95).clip(0, 1), p, [c[i] for c in CORES[e]]) for i in range(3)], 2), LADO // 2, LADO // 2) for k in range(QUADROS)]


def nomes():
    return [f"uvrs{e}{v}" for e in CORES for v in "abc"]


def montar(jogo, saida):
    import gerar_magias_iwd2 as gm
    molde, saida = bytes(gm.Leitor(Path(jogo)).ler(MOLDE, "vvc")), Path(saida)
    if molde[8:16].upper() != MOLDE.upper().encode():
        raise ValueError("o molde do .vvc mudou")
    saida.mkdir(parents=True, exist_ok=True)
    for n in nomes():
        (saida / f"{n}.bam").write_bytes(gravar(figura(n[4:6], "abc".index(n[6])), [list(range(QUADROS))]))
        (saida / f"{n}.vvc").write_bytes(molde[:8] + n.upper().encode().ljust(8, b"\0") + molde[16:])
    return 0


def do_ataque(d, h):
    """a cor (o numero da gestos.c) do elemento de maior dano deste ataque, como a gestos.c escolhe; None = nenhum elemento"""
    d0, maior, cor = struct.unpack_from("<I", d, 0x6A)[0], -1, None
    n, i = struct.unpack_from("<HH", d, h + 0x1E)
    for z in range(d0 + 48 * i, d0 + 48 * (i + n), 48):
        op, p1, tipo = struct.unpack_from("<H", d, z)[0], struct.unpack_from("<i", d, z + 4)[0], struct.unpack_from("<H", d, z + 10)[0]
        if op == 25 or op == 12 and tipo not in COMUNS:
            dado, lados = struct.unpack_from("<Ii", d, z + 0x1C)
            v = 0 if op == 25 else 2 * p1 + dado * (lados + 1)
            if v > maior or cor is None:
                maior, cor = v, 4 if op == 25 else TIPO.get(tipo, 0)
    return cor


def armas(jogo):
    """[(item, "perto" ou "longe", cor)] de 100% dos itens do jogo; cor 0 = elemento que a gestos.c nao conhece"""
    import gerar_magias_iwd2 as gm
    l, out = gm.Leitor(Path(jogo)), []
    for n in sorted(l.nomes("itm")):
        d = bytes(l.ler(n, "itm"))
        if d[:4] != b"ITM ":
            continue
        o, k = struct.unpack_from("<IH", d, 0x64)
        for h in range(o, o + 56 * k, 56):
            if d[h] in (1, 2, 4) and (c := do_ataque(d, h)) is not None:
                out.append((n, "perto" if d[h] == 1 else "longe", c))
    return out


def pedidas(fonte=FONTE):
    """as figuras que a gestos.c pede: UVRS mais as duas letras da tabela dela"""
    t = re.search(r"RASTRO\[13\]\[3\] = \{([^;]*)\};", Path(fonte).read_text(encoding="utf-8"))
    return sorted(f"uvrs{x.lower()}{v}" for x in re.findall(r'"([A-Z]{2})"', t[1]) for v in "abc") if t else []


def conferir(jogo, fonte=FONTE):
    import gerar_magias_iwd2 as gm
    l, ruim = gm.Leitor(Path(jogo)), []
    if pedidas(fonte) != sorted(nomes()):
        ruim.append("a gestos.c pede figuras que nao sao estas")
    for n in nomes():
        try:
            if bytes(l.ler(n, "vvc"))[8:16].rstrip(b"\0").lower() != n.encode() or len(abrir(bytes(l.ler(n, "bam")))[0]) != QUADROS:
                ruim.append(f"{n}: figura diferente")
        except KeyError:
            ruim.append(f"{n}: falta")
    return ruim


def folha(destino, z=3):
    o = Image.new("RGB", (LADO * z * QUADROS, LADO * z * len(CORES)), (118, 96, 72))
    for j, e in enumerate(CORES):
        for k, (q, _, _) in enumerate(figura(e, 0)):
            chao = np.full((LADO, LADO, 3), (118, 96, 72), float)
            o.paste(Image.fromarray((chao + q).clip(0, 255).astype(np.uint8)).resize((LADO * z,) * 2, Image.LANCZOS), (LADO * z * k, LADO * z * j))
    o.save(destino)


def main(a):
    if len(a) == 3 and a[0] == "montar":
        return montar(a[1], a[2])
    if len(a) == 2 and a[0] == "folha":
        return folha(a[1]) or 0
    if len(a) == 2 and a[0] == "armas":
        r = sorted(set(armas(a[1])))
        for onde in ("perto", "longe"):
            print(onde, len({n for n, o, _ in r if o == onde}), {c: sum(1 for _, o, x in r if o == onde and x == c) for c in sorted({x for _, o, x in r if o == onde})})
        ruim = [n for n, _, c in r if not c]
        print(f"{len(ruim)} arma(s) com elemento e sem rastro", *ruim[:20])
        return int(bool(ruim))
    if len(a) == 2 and a[0] == "conferir":
        r = conferir(a[1])
        print(*(r or ["as 18 figuras do rastro no lugar"]), sep="\n")
        return int(bool(r))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
