#!/usr/bin/env python3
"""chapeu_antigo.py - P126 da EET: o Chapéu de Mago (MH) e o elmo HELM22 (JC) nas alturas de corpo que não os têm.

Nada é desenhado. O elmo H0 existe em toda altura e diz onde a cabeça está em cada quadro:
  corpo novo (WQN, WQM, WQS)    mesmo movimento e mesmo quadro do WQL, deslocado o que o H0 se desloca de uma altura para a outra
  corpo do BG1 (WPL, WPM, WPS)  a cabeça ereta do WQL na mesma direção (caindo, a queda dele no mesmo instante), pregada no casco do H0; leste = oeste espelhado
  figura do inventário (INV)    a do WPL, deslocada pelo H0
  raças novas                   o WQL ou o WQN na escala da raça, com a tabela RACAS, o escala() e o arma_da_figura() do gerar_corpos.py da EET
Corpo novo com encaixe ruim num quadro usa o deslocamento do quadro bom mais perto; corpo do BG1 caído com encaixe abaixo de 0,3 fica sem chapéu (caiu da cabeça).
Lê o jogo e escreve só na pasta dada (fora do git: é arte do jogo comprado).
Uso: python3 chapeu_antigo.py JOGO SAIDA [--folha PNG]     Saída 0 = gerou tudo com encaixe médio >= 0,6; 1 = algum abaixo; 2 = uso errado"""
import argparse
import concurrent.futures
import sys
from pathlib import Path

import numpy as np

from estocada_antiga import Bam, engorda, escrever, leitor

NOVOS, VELHOS = ("WQN", "WQM", "WQS"), ("WPL", "WPM", "WPS")
MOV_NOVO = ("A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "CA", "G1", "SA", "SS", "SX")
MOV_VELHO = tuple(m + e for m in ("A1", "A2", "A3", "A4", "A5", "A6", "CA", "G1", "SA", "SX", "W2") for e in ("", "E"))
MINIMO = 0.6


class Alvo:
    """A silhueta que se quer cobrir, pronta para muitas comparações"""

    def __init__(self, p, borda=40):
        self.p, self.o = p, (int(p[0].min()) - borda, int(p[1].min()) - borda) if len(p[0]) else (0, 0)
        self.fina = np.zeros((2 * borda + 80, 2 * borda + 80), bool)
        self.fina[p[0] - self.o[0], p[1] - self.o[1]] = True
        self.gorda = engorda(self.fina)

    def nota(self, b, dy, dx):
        y, x = b[0] + dy - self.o[0], b[1] + dx - self.o[1]
        cabe = (y >= 0) & (x >= 0) & (y < self.fina.shape[0]) & (x < self.fina.shape[1])
        y, x = y[cabe], x[cabe]
        return min(2 * self.gorda[y, x].sum() / (len(self.p[0]) + len(b[0])), 1) + 0.05 * self.fina[y, x].sum() / len(b[0])


def forma(alvo, b, folga=2, no_topo=False):
    """(encaixe, dy, dx) de duas cabeças: só a silhueta, alinhada pelo topo e pelo meio. no_topo: o H0 antigo cobre o rosto, e com folga o chapéu descia"""
    if not isinstance(alvo, Alvo):
        alvo = Alvo(alvo)
    a = alvo.p
    if not len(a[0]) or not len(b[0]):
        return 0.0, 0, 0
    dy0, dx0 = int(a[0].min() - b[0].min()), round(a[1].mean() - b[1].mean())
    if no_topo:  # o meio das 5 linhas de cima, onde os dois cascos são iguais
        dx0 = round(a[1][a[0] < a[0].min() + 5].mean() - b[1][b[0] < b[0].min() + 5].mean())
        return float(min(alvo.nota(b, dy0, dx0), 1.0)), dy0, dx0
    v, dy, dx = max((alvo.nota(b, dy, dx), dy, dx) for dy in range(dy0 - folga, dy0 + folga + 1) for dx in range(dx0 - folga, dx0 + folga + 1))
    return float(min(v, 1.0)), dy, dx


def casco(p):
    """Só o casco do H0 (cores 64 a 75): o dos corpos antigos tem chifres, o dos novos não, e a silhueta inteira escolhia a pose errada"""
    c = (p[2] >= 64) & (p[2] <= 75)
    return (p[0][c], p[1][c], p[2][c]) if c.sum() >= 6 else p


def espelho(p):
    return p[0], -p[1], p[2]


def quadro(p, dy, dx, transp):
    ys, xs, ind = p
    if not len(ys):
        return np.full((1, 1), transp, np.uint8), 0, 0
    ys, xs = ys + dy, xs + dx
    q = np.full((ys.max() - ys.min() + 1, xs.max() - xs.min() + 1), transp, np.uint8)
    q[ys - ys.min(), xs - xs.min()] = ind
    return q, -int(xs.min()), -int(ys.min())


def novo(ler, w, h, mov):
    fonte, de, para = ler(f"WQL{w}{mov}"), ler(f"WQLH0{mov}"), ler(f"{h}H0{mov}")
    if not (fonte and de and para) or ler(f"{h}{w}{mov}"):
        return None
    qs, notas, onde, achados = [], [], {}, []
    for c, seq in enumerate(para.ciclos):  # o G1 tem contagens diferentes entre as alturas: casa por direção e tempo, não pelo número do quadro
        for t, k in enumerate(seq):
            onde.setdefault(k, (c, t))
    for k in range(len(para.quadros)):
        c, t = onde.get(k, (len(de.ciclos), 0))
        seq = de.ciclos[c] if c < len(de.ciclos) and c < len(fonte.ciclos) else []
        seq2 = fonte.ciclos[c] if seq else []
        if not seq or not seq2 or not len(para.pontos(k)[0]):
            qs.append((np.full((1, 1), fonte.transp, np.uint8), 0, 0))
            continue
        v, dy, dx = forma(para.pontos(k), de.pontos(seq[t % len(seq)]))
        achados.append((k, c, t, seq2[t % len(seq2)], v, dy, dx))
        qs.append(None)
    for k, c, t, k2, v, dy, dx in achados:
        if v < 0.6:  # a mão ou o corpo cobre o elmo: vale o deslocamento do quadro bom mais perto na mesma direção
            v, dy, dx = min(((abs(t - t3), v3, y3, x3) for _k, c3, t3, _k2, v3, y3, x3 in achados if c3 == c and v3 >= 0.6), default=(0, v, dy, dx))[1:]
        qs[k] = quadro(fonte.pontos(k2), dy, dx, fonte.transp)
        notas.append(v)
    return escrever(qs, para.ciclos, fonte.paleta, fonte.transp), float(np.mean(notas or [0])), min(notas or [0])


def pose(ler, w, mov, d, fracao):
    """(casco do H0, pontos do chapéu) do WQL para a direção d (0 a 4, sul a norte pelo oeste). Em pé, sempre a cabeça ereta do início do golpe: a
    silhueta do casco é redonda demais para escolher pose (25/12/2026: de frente saía a copa vista de trás). Caindo, a queda do WQL no mesmo instante."""
    m = {"SA": "SA", "SX": "SX"}.get(mov.removesuffix("E"), "A1")
    h0, c = ler(f"WQLH0{m}"), ler(f"WQL{w}{m}")
    a, b = h0.ciclos[2 * d], c.ciclos[2 * d]
    t = 0 if m == "A1" else round(fracao * (len(a) - 1))
    return casco(h0.pontos(a[t])), c.pontos(b[t])


def velho(ler, w, h, mov, pal):
    para = ler(f"{h}H0{mov}")
    if not para or ler(f"{h}{w}{mov}"):
        return None
    qs, notas, onde = [], [], {}
    for c, seq in enumerate(para.ciclos):
        for t, k in enumerate(seq):
            onde.setdefault(k, (c % 8, t / max(len(seq) - 1, 1)))
    for k in range(len(para.quadros)):
        alvo, (d, fracao) = casco(para.pontos(k)), onde.get(k, (0, 0))
        if len(alvo[0]) < 6:  # quadro vazio do jogo é um marcador de 1 ponto: sem isto saía um chapéu sozinho no ar
            qs.append((np.full((1, 1), pal.transp, np.uint8), 0, 0))
            continue
        x, y = pose(ler, w, mov, 8 - d if d > 4 else d, fracao)
        if d > 4:
            x, y = espelho(x), espelho(y)
        v, dy, dx = forma(alvo, x, no_topo=True)
        if v < 0.3 and mov[:2] in ("SA", "SX"):
            qs.append((np.full((1, 1), pal.transp, np.uint8), 0, 0))
            continue
        qs.append(quadro(y, dy, dx, pal.transp))
        notas.append(v)
    return escrever(qs, para.ciclos, pal.paleta, pal.transp), float(np.mean(notas or [0])), min(notas or [0])


def figura(ler, w, h):
    fonte, de, para = ler(f"WPL{w}INV"), ler("WPLH0INV"), ler(f"{h}H0INV")
    if not (fonte and de and para) or ler(f"{h}{w}INV"):
        return None
    v, dy, dx = forma(casco(para.pontos(para.ciclos[0][0])), casco(de.pontos(de.ciclos[0][0])), 4)
    return escrever([quadro(fonte.pontos(k), dy, dx, fonte.transp) for k in range(len(fonte.quadros))], fonte.ciclos, fonte.paleta, fonte.transp), v, v


def uma(args):
    """todos os arquivos de um chapéu numa altura"""
    jogo, w, h = args
    ler = leitor(jogo)
    if h in NOVOS:
        r = {f"{h}{w}{m}": novo(ler, w, h, m) for m in MOV_NOVO}
        if h == "WQN":  # a figura da letra N não tem corpo do BG1 que a traga, e as raças femininas saem dela
            r[f"WPN{w}INV"] = figura(ler, w, "WPN")
    else:
        pal = ler(f"WQL{w}A1")
        r = {f"{h}{w}{m}": velho(ler, w, h, m, pal) for m in MOV_VELHO}
        r[f"{h}{w}INV"] = figura(ler, w, h)
    return {n: x for n, x in r.items() if x}


def gerar(jogo):
    r = {}
    with concurrent.futures.ProcessPoolExecutor(5) as ex:
        for x in ex.map(uma, [(jogo, w, h) for w in ("MH", "JC") for h in NOVOS + VELHOS]):
            r |= x
    return r


class _Fonte:
    """O que o arma_da_figura() da EET pede: tem(nome) e k.pega(nome), olhando primeiro o que acabou de ser gerado"""

    def __init__(self, jogo, feitos):
        from lojas_itens import Leitor
        self.l, self.feitos, self.k = Leitor(jogo), feitos, self
        self.nomes = {x.upper() for x in self.l.nomes("bam")}

    def tem(self, n, _tipo):
        return n in self.feitos or n in self.nomes

    def pega(self, n, _tipo):
        return self.feitos[n][0] if n in self.feitos else self.l.ler(n.lower(), "bam")


def das_racas(jogo, feitos):
    """o chapéu nas alturas das raças novas; só o que o jogo não tem"""
    import gerar_corpos as gc
    f, r = _Fonte(jogo, feitos), {}
    for nome, linha in gc.RACAS.items():
        base, conjunto, sx, sy = linha[3], linha[4], linha[5], linha[6]
        for w in ("MH", "JC"):
            for m in MOV_NOVO:
                n = f"{conjunto}{w}{m}"
                if f.tem(n, gc.BAM) or not f.tem(f"{base}{w}{m}", gc.BAM):
                    continue
                qs, ciclos, pal, _ = gc.le_quadros(f.pega(f"{base}{w}{m}", gc.BAM))
                r[n] = (gc.grava_bam([gc.escala(*q, sx, sy) for q in qs], ciclos, pal), 1.0, 1.0)
            n = f"WP{conjunto[2]}{w}INV"
            if nome not in gc.JA_TEM and not f.tem(n, gc.BAM):
                r[n] = (gc.arma_da_figura(f, nome, w), 1.0, 1.0)
    return r


def folha(ler, feitos, png):
    """Por linha: corpo com H0 e o mesmo quadro com o chapéu, em cinco direções"""
    from PIL import Image
    casos = [("WQL", "CHMB1", "A1"), ("WQN", "CEMB1", "A1"), ("WQM", "CEFB1", "A1"), ("WQS", "CDMB1", "A1"), ("WQS", "CDMB1", "CA"), ("WPL", "QHMF1", "A1"), ("WPM", "QEMF1", "A1"),
             ("WPS", "QDMF1", "A1"), ("WPL", "QHMF1", "G1"), ("WPL", "QHMF1", "A1E"), ("WHN", "ZHFB1", "A1"), ("WNV", "ZNFB1", "G1"), ("WJJ", "ZKFB1", "A1"), ("WQN", "CEMB1", "SA"), ("WPS", "QDMF1", "SX")]
    lado, z = 72, 2
    im = Image.new("RGB", (15 * lado, len(casos) * lado), (90, 110, 90))
    px = im.load()

    def por(b, k, x0, y0):
        ys, xs, ind = b.pontos(k)
        for y, x, i in zip(ys.tolist(), xs.tolist(), ind.tolist()):
            a, c = x0 + lado // 2 + x, y0 + lado - 14 + y
            if x0 <= a < x0 + lado and y0 <= c < y0 + lado:
                px[a, c] = (b.paleta[4 * i + 2], b.paleta[4 * i + 1], b.paleta[4 * i])
    for li, (h, corpo, mov) in enumerate(casos):
        velhos = h.startswith("WP")
        for i, c in enumerate((5, 6, 7, 5, 6) if mov.endswith("E") else (0, 1, 2, 3, 4) if velhos else (0, 2, 4, 6, 8)):
            for j, w in enumerate(("H0", "MH", "JC")):
                n = f"{h}{w}{mov}"
                b, corpo_b = Bam(feitos[n][0]) if n in feitos else ler(n), ler(corpo + mov)
                for x in (corpo_b, b):
                    if x and c < len(x.ciclos) and x.ciclos[c]:
                        por(x, x.ciclos[c][min(4, len(x.ciclos[c]) - 1)], (3 * i + j) * lado, li * lado)
    im.resize((im.width * z, im.height * z), Image.NEAREST).save(png)


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("jogo", type=Path)
    ap.add_argument("saida", type=Path)
    ap.add_argument("--folha", type=Path)
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        ap.error("o jogo não tem chitin.key")
    ler = leitor(a.jogo)
    feitos = gerar(a.jogo)
    feitos |= das_racas(a.jogo, feitos)
    a.saida.mkdir(parents=True, exist_ok=True)
    for n, (d, _m, _p) in feitos.items():
        (a.saida / f"{n}.BAM").write_bytes(d)
    grupos = {}
    for n, (_d, m, p) in feitos.items():
        grupos.setdefault(n[:5] + (" INV" if n.endswith("INV") else ""), []).append((m, p))
    for g, x in sorted(grupos.items()):
        print(f"{g:10} {len(x):2} arquivos, encaixe médio {np.mean([m for m, _ in x]):.2f}, pior quadro {min(p for _, p in x):.2f}")
    ruins = [n for n, (_d, m, _p) in feitos.items() if m < MINIMO]
    print(f"{len(feitos)} arquivos; abaixo de {MINIMO}: {ruins}")
    if a.folha:
        folha(ler, feitos, a.folha)
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
