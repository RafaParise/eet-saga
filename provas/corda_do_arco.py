#!/usr/bin/env python3
"""corda_do_arco.py - P297: a corda do arco, que nenhum desenho dos jogos tem (pc-linux, 27/12/2026; leva seguinte a final)

As pontas da corda sao os dois pontos mais distantes da vara, medidos no arco de FABRICA (sem flecha). Parado, andando e depois de soltar, a corda vai reta de ponta a ponta;
na mira (posicoes 5, 6 e 7 do SA) vai da ponta a mao que puxa e dela a outra ponta: a mao e a que o flecha_na_corda.py da EET mediu. O que o tronco cobre, de lado e de costas, nao se desenha.
Um ponto de largura, so onde nao ha arco nem flecha, na faixa 16 (metal), que todo arco pinta: a corda fica clara no arco comum e no tom do arco magico.
Uso: python3 corda_do_arco.py JOGO SAIDA [--ver CONJUNTO]     le JOGO/override (com flecha, se houver) e grava ???BWSA, ???BSSA, ???BWG1 e ???BSG1 em SAIDA (nos corpos antigos do BG1, WP*, tambem a metade E de cada um). --ver desenha a folha em SAIDA/ver.png
Besta (???CBSX e ???CBG1): do arco dela, na faixa da armadura, ate a noz (onde o virote comeca) enquanto carregada; reta depois do tiro e andando. Saida 0 = gerou.
"""
import re
import sys
from pathlib import Path

import flecha_na_cor as f
import numpy as np

sys.path.append(str(f.EET))
import flecha_na_corda as fl  # noqa: E402

NOZ = .55  # quanto da coronha, da frente para tras, a corda anda ao carregar (o virote ocupa .65)
CORDA, CURTA = 4, 9  # o tom mais claro do metal: no 7 a corda do arco longo comum saia da cor da madeira e sumia no chao (visto em jogo, 27/12); menos que CURTA entre as pontas = arco de frente ou escondido
ANDAR = ("G1", *(f"G1{i}" for i in range(1, 10)))


def pontas(q):
    """((x, y), (x, y)) dos dois pontos mais distantes do arco, em volta do pe, ou None"""
    m, cx, cy = q
    y, x = np.nonzero((m >= 52) & (m < 64))  # a vara e couro
    if len(x) < 6:
        return None
    p = np.stack([x - cx, y - cy], 1)
    d = ((p[:, None] - p[None]) ** 2).sum(2)
    a, b = np.unravel_index(d.argmax(), d.shape)
    return (tuple(int(v) for v in p[a]), tuple(int(v) for v in p[b])) if d[a, b] >= CURTA ** 2 else None


def linha(limpo, corpo, elmo, d, k, mira, sx=1.0, sy=1.0, base=None, mao=fl.MAO, frente=(0, 1, 2)):
    """os pontos da corda que se veem. limpo = o arco do conjunto; base = o do conjunto de origem (e nele que a mao foi medida)"""
    p = pontas(limpo)
    if not p:
        return []
    a, b = p
    puxa = fl.pontas(base or limpo, elmo, d, mao) if mira else None
    if puxa:
        h = puxa[0][0] * sx, puxa[0][1] * sy
        pts = fl.reta(a, h) + fl.reta(h, b)
    else:
        pts = fl.reta(a, b)
    if d in frente or corpo is None:
        return pts
    c = fl.centro(corpo)
    return [(x, y) for x, y in pts if not (c and abs(x / sx - c[0]) <= fl.TRONCO and fl.tem(corpo, round(x / sx), round(y / sy), 4))]


def corda_da_besta(q, corpo, d, puxada, frente=(0, 1, 2)):
    """os pontos da corda da besta que se veem; [] = apontada para quem olha, ou pequena demais"""
    m, cx, cy = q
    ys, xs = np.nonzero((m >= 52) & (m < 64))  # a coronha
    ay, ax = np.nonzero((m >= 64) & (m < 76))  # o arco
    if len(xs) < 6 or len(ax) < 5:
        return []
    a, b = np.stack([ax, ay], 1), np.stack([xs, ys], 1).astype(float)
    dist = ((a[:, None] - a[None]) ** 2).sum(2)
    i, k = np.unravel_index(dist.argmax(), dist.shape)
    if dist[i, k] < CURTA ** 2:
        return []
    meio = b.mean(0)
    eixo = np.linalg.svd(b - meio, full_matrices=False)[2][0]
    if (a.mean(0) - meio) @ eixo < 0:
        eixo = -eixo
    t, fora = (b - meio) @ eixo, np.abs((b - meio) @ np.array([-eixo[1], eixo[0]]))
    if t.max() - t.min() < 5:
        return []
    e = lambda p: (float(p[0] - cx), float(p[1] - cy))  # noqa: E731
    na_linha = b[fora <= 1.2]
    noz = na_linha[np.abs((na_linha - meio) @ eixo - (t.max() - NOZ * (t.max() - t.min()))).argmin()]
    pts = fl.reta(e(a[i]), e(noz)) + fl.reta(e(noz), e(a[k])) if puxada else fl.reta(e(a[i]), e(a[k]))
    if d in frente or corpo is None or not (c := fl.centro(corpo)):
        return pts
    return [(x, y) for x, y in pts if not (abs(x - c[0]) <= fl.TRONCO and fl.tem(corpo, x, y, 4))]


def poe(q, pts):
    if not pts:
        return q
    m, cx, cy = q
    xs, ys = zip(*pts)
    x0, y0 = min(-cx, *xs), min(-cy, *ys)
    t = np.zeros((max(m.shape[0] - cy, max(ys) + 1) - y0, max(m.shape[1] - cx, max(xs) + 1) - x0), np.uint8)
    t[-cy - y0:-cy - y0 + m.shape[0], -cx - x0:-cx - x0 + m.shape[1]] = m
    for x, y in pts:
        if t[y - y0, x - x0] < 2:
            t[y - y0, x - x0] = CORDA
    return t, -x0, -y0


class Desenhista:
    def __init__(self, j):
        self.j, self.memo = j, {}
        raca = {r[4]: (r[3], r[5], r[6]) for r in f.gc.RACAS.values()}
        self.origem = lambda alt: raca.get(alt, (alt, 1.0, 1.0))

    def le(self, n, fabrica=True):
        k = n, fabrica
        if k not in self.memo:
            j = self.j
            tem = (n, f.cb.BAM) in j.k.r
            b = j.k.ler(n, f.cb.BAM) if fabrica and tem else j.pega(n, f.cb.BAM) if tem or n + ".BAM" in j.k.ov else None
            self.memo[k] = f.gc.le_quadros(b) if b else None
        return self.memo[k]

    def corpo(self, nome, mov, d, k, parte=""):
        """o quadro do corpo naquele ciclo; andando, o corpo mora repartido em varios arquivos"""
        for m in ANDAR if mov == "G1" else (mov,):
            b = self.le(nome + m + parte)
            if b and d < len(b[1]) and k < len(b[1][d]) and b[1][d][k] < len(b[0]) and b[0][b[1][d][k]][0].size > 4:
                return b[0][b[1][d][k]]
        return None

    def arco(self, alt, arma, mov):
        nome, (de, sx, sy) = f"{alt}{arma}{mov}", self.origem(alt)
        hoje, limpo, base = self.le(nome, False), self.le(nome), self.le(f"{de}{arma}{mov}")
        if not hoje or not limpo or de not in fl.CORPO:
            return None
        elmo, novos, feitos = self.le(f"{de}H0{mov}"), list(hoje[0]), set()
        for c, qs in enumerate(limpo[1]):
            d = c % 9
            for k, i in enumerate(qs):
                if i in feitos:
                    continue
                corpo = self.corpo(fl.CORPO[de], mov, c, k)
                mira = mov == "SA" and k in fl.MIRA
                if pts := linha(limpo[0][i], corpo, elmo[0][elmo[1][c][k]] if mira else None, d, k, mira, sx, sy, base[0][base[1][c][k]] if mira else None):
                    novos[i] = poe(hoje[0][i], pts)
                    feitos.add(i)
        return novos, hoje

    def besta(self, alt, mov, parte=""):
        nome, (de, *_), velho = f"{alt}CB{mov}{parte}", self.origem(alt), fl.CORPO_ANTIGO.get(alt)
        hoje, limpo = self.le(nome, False), self.le(nome)
        if not hoje or not limpo or not (velho or de in fl.CORPO):
            return None
        novos, feitos, n = list(hoje[0]), set(), 8 if velho else 9
        depois = {i for c in limpo[1] for i in (c[len(c) // 2:] if mov == "SX" else c)}
        frente = fl.FRENTE_ANTIGA if velho else (0, 1, 2)
        for c, qs in enumerate(limpo[1]):
            for k, i in enumerate(qs):
                if i in feitos or i >= len(novos):
                    continue
                corpo = self.corpo(velho, mov, c, k, parte) if velho else self.corpo(fl.CORPO[de], mov, c, k) if de == alt else None
                if pts := corda_da_besta(limpo[0][i], corpo, c % n, i not in depois, frente):
                    novos[i] = poe(hoje[0][i], pts)
                    feitos.add(i)
        return novos, hoje

    def antigo(self, alt, arma, mov, parte):
        """corpo antigo do BG1: 8 direcoes repartidas em dois arquivos ("" e "E"), corpo inteiro num arquivo por movimento"""
        nome = f"{alt}{arma}{mov}{parte}"
        hoje, limpo, corpo = self.le(nome, False), self.le(nome), self.le(f"{fl.CORPO_ANTIGO[alt]}{mov}{parte}")
        if not hoje or not limpo or not corpo:
            return None
        elmo, novos, feitos = self.le(f"{alt}H0{mov}{parte}") if mov == "SA" else None, list(hoje[0]), set()
        for c, qs in enumerate(limpo[1]):
            d = c % 8
            for k, i in enumerate(qs) if d in fl.DIRECOES_ANTIGAS[parte] else ():
                if i in feitos or c >= len(corpo[1]) or k >= len(corpo[1][c]):
                    continue
                mira = mov == "SA" and k in fl.MIRA_ANTIGA
                if pts := linha(limpo[0][i], corpo[0][corpo[1][c][k]], elmo[0][elmo[1][c][k]] if mira else None, d, k, mira, mao=fl.MAO_ANTIGA[alt], frente=fl.FRENTE_ANTIGA):
                    novos[i] = poe(hoje[0][i], pts)
                    feitos.add(i)
        return novos, hoje


def gerar(j):
    z, out = Desenhista(j), {}
    for n in sorted(x for x in j.nomes(f.cb.BAM) if re.fullmatch(r"W(?!P)\w\wB[WS](SA|G1)", x)):
        if r := z.arco(n[:3], n[3:5], n[5:]):
            out[n + ".BAM"] = f.gc.grava_bam(r[0], r[1][1], r[1][2])
    for n in sorted(x for x in j.nomes(f.cb.BAM) if re.fullmatch(r"W(?!P)\w\wCB(SX|G1)|WP[LMS]CB(SX|G1)E?", x)):
        if r := z.besta(n[:3], n[5:7], n[7:]):
            out[n + ".BAM"] = f.gc.grava_bam(r[0], r[1][1], r[1][2])
    for n in sorted(x for x in j.nomes(f.cb.BAM) if x[:3] in fl.CORPO_ANTIGO and re.fullmatch(r"WP\wB[WS](SA|G1)E?", x)):
        if r := z.antigo(n[:3], n[3:5], n[5:7], n[7:]):
            out[n + ".BAM"] = f.gc.grava_bam(r[0], r[1][1], r[1][2])
    return out


def ver(j, alt, bams, destino, arma="BW"):
    from PIL import Image  # noqa: PLC0415
    z, T, L = Desenhista(j), 70, []
    velho = fl.CORPO_ANTIGO.get(alt)
    corpo = velho or fl.CORPO[z.origem(alt)[0]]
    tiro = "SA" if arma == "BW" else "SX"
    for mov, cs, n in ((tiro, (0, 1, 2, 3, 4), 12), (tiro + "E", (5, 6, 7), 12), ("G1", (8, 10, 12, 0, 2), 10)) if velho else ((tiro, (0, 2, 4, 6, 8), 12), ("G1", (9, 11, 13, 15, 2, 4), 12)):
        a = f.gc.le_quadros(bams[f"{alt}{arma}{mov}.BAM"])
        for c in cs:
            lin = []
            for k in range(n):
                im = np.zeros((T, T, 3), np.uint8) + 60
                for q, da_arma in ((z.corpo(corpo, mov, c, k), False), (a[0][a[1][c][k]] if k < len(a[1][c]) else None, True)):
                    if q is None or q[0].size < 4:
                        continue
                    m, cx, cy = q
                    for y, x in zip(*np.nonzero(m > 1)):
                        Y, X, v = y - cy + 55, x - cx + 35, int(m[y, x])
                        if 0 <= Y < T and 0 <= X < T:
                            im[Y, X] = ((255, 255, 255) if v == CORDA else (90, 230, 90) if v in (20, 25, 31, 33) else (150, 160, 230) if 64 <= v < 76 else (230, 170, 50)) if da_arma else (200, 150, 120) if 40 <= v < 52 else (95, 95, 95)
                lin.append(im)
            L.append(np.hstack(lin + [np.zeros((T, T, 3), np.uint8)] * (12 - n)))
    im = Image.fromarray(np.vstack(L))
    im.resize((im.width * 2, im.height * 2), 0).save(destino)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    j, saida = f.cb.Jogo(Path(argv[0]), f.EET), Path(argv[1])
    saida.mkdir(parents=True, exist_ok=True)
    bams = gerar(j)
    for n, b in bams.items():
        (saida / n).write_bytes(b)
    if "--ver" in argv:
        alt = argv[argv.index("--ver") + 1]
        ver(j, alt, bams, saida / "ver.png")
        ver(j, alt, bams, saida / "ver-besta.png", "CB")
    print(len(bams), "arquivos de arco e besta com corda")
    return int(not bams)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
