#!/usr/bin/env python3
"""corda_do_arco.py - P297: a corda do arco, que nenhum desenho dos jogos tem (pc-linux, 27/12/2026; leva seguinte a final)

As pontas da corda sao os dois pontos mais distantes da vara, medidos no arco de FABRICA (sem flecha). Parado, andando e depois de soltar, a corda vai reta de ponta a ponta;
na mira (posicoes 5, 6 e 7 do SA) vai da ponta a mao que puxa e dela a outra ponta: a mao e a que o flecha_na_corda.py da EET mediu. O que o tronco cobre, de lado e de costas, nao se desenha.
Um ponto de largura, so onde nao ha arco nem flecha, na faixa 16 (metal), que todo arco pinta: a corda fica clara no arco comum e no tom do arco magico.
Uso: python3 corda_do_arco.py JOGO SAIDA [--ver CONJUNTO]     le JOGO/override (com flecha, se houver) e grava ???BWSA, ???BSSA, ???BWG1 e ???BSG1 em SAIDA. --ver desenha a folha em SAIDA/ver.png
Fora: os corpos antigos do BG1 (WP*) e a besta. Saida 0 = gerou.
"""
import re
import sys
from pathlib import Path

import flecha_na_cor as f
import numpy as np

sys.path.append(str(f.EET))
import flecha_na_corda as fl  # noqa: E402

CORDA, CURTA = 7, 9  # tom claro do metal; menos que isso entre as pontas = arco de frente ou escondido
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


def linha(limpo, corpo, elmo, d, k, mira, sx=1.0, sy=1.0, base=None):
    """os pontos da corda que se veem. limpo = o arco do conjunto; base = o do conjunto de origem (e nele que a mao foi medida)"""
    p = pontas(limpo)
    if not p:
        return []
    a, b = p
    mao = fl.pontas(base or limpo, elmo, d) if mira else None
    if mao:
        h = mao[0][0] * sx, mao[0][1] * sy
        pts = fl.reta(a, h) + fl.reta(h, b)
    else:
        pts = fl.reta(a, b)
    if d in (0, 1, 2) or corpo is None:
        return pts
    c = fl.centro(corpo)
    return [(x, y) for x, y in pts if not (c and abs(x / sx - c[0]) <= fl.TRONCO and fl.tem(corpo, round(x / sx), round(y / sy), 4))]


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

    def corpo(self, nome, mov, d, k):
        """o quadro do corpo naquele ciclo; andando, o corpo mora repartido em varios arquivos"""
        for m in ANDAR if mov == "G1" else (mov,):
            b = self.le(nome + m)
            if b and d < len(b[1]) and k < len(b[1][d]) and b[0][b[1][d][k]][0].size > 4:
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


def gerar(j):
    z, out = Desenhista(j), {}
    for n in sorted(x for x in j.nomes(f.cb.BAM) if re.fullmatch(r"W(?!P)\w\wB[WS](SA|G1)", x)):
        if r := z.arco(n[:3], n[3:5], n[5:]):
            out[n + ".BAM"] = f.gc.grava_bam(r[0], r[1][1], r[1][2])
    return out


def ver(j, alt, bams, destino):
    from PIL import Image  # noqa: PLC0415
    z, T, L = Desenhista(j), 70, []
    corpo = fl.CORPO[z.origem(alt)[0]]
    for mov, cs, n in (("SA", (0, 2, 4, 6, 8), 12), ("G1", (9, 11, 13, 15, 2, 4), 12)):
        a = f.gc.le_quadros(bams[f"{alt}BW{mov}.BAM"])
        for c in cs:
            lin = []
            for k in range(n):
                im = np.zeros((T, T, 3), np.uint8) + 60
                for q, arma in ((z.corpo(corpo, mov, c, k), False), (a[0][a[1][c][k]] if k < len(a[1][c]) else None, True)):
                    if q is None:
                        continue
                    m, cx, cy = q
                    for y, x in zip(*np.nonzero(m > 1)):
                        Y, X, v = y - cy + 55, x - cx + 35, int(m[y, x])
                        if 0 <= Y < T and 0 <= X < T:
                            im[Y, X] = ((255, 255, 255) if v == CORDA else (90, 230, 90) if v in (20, 25, 31, 33) else (230, 170, 50)) if arma else (200, 150, 120) if 40 <= v < 52 else (95, 95, 95)
                lin.append(im)
            L.append(np.hstack(lin))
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
        ver(j, argv[argv.index("--ver") + 1], bams, saida / "ver.png")
    print(len(bams), "arquivos de arco com corda")
    return int(not bams)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
