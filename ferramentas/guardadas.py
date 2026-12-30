#!/usr/bin/env python3
"""guardadas.py - P125 da EET: o desenho de cada arma GUARDADA no corpo (costas ou cintura), feito do desenho da propria arma na mao.

O motor so desenha a arma da mao. Quem troca uma pela outra e a biblioteca gestos.so, que so mexe no que se ve. Para cada conjunto de armas (WQL, WQN...) e cada par
de letras sai um arquivo pequeno, CONJUNTO + LETRAS + GD (a segunda arma: ...OGD). Os desenhos da arma na mao nao mudam. As cores sao as mesmas faixas, entao a arma
guardada pega sozinha a cor do item.
Corpos antigos do Baldur's Gate 1 (WPL, WPM, WPS): 16 direcoes em vez de 9 (o lado direito tem desenho proprio, nos arquivos terminados em E), entao 32 ciclos: 0 a 15 atras,
16 a 31 na frente. Direcao par: os grupos do G1 e depois os do CA; impar so existe andando, no W2.
Ciclos do GD: 0 a 8 = o que se desenha ANTES do corpo (atras dele), 9 a 17 = DEPOIS (na frente), um por direcao; um dos dois e vazio. O quadro e o do corpo contado em fila:
todos os grupos do G1 (parado, andar, virar a cabeca...), os do CA (conjurar) e, no fim, o SA e o SX (arco e besta: as poses de usar varinha e pocao, usadas.py). A arma acompanha o tronco pelo lugar do elmo naquele mesmo quadro.
Uso: python3 guardadas.py montar JOGO SAIDA [--so WQL] [--letras S1,S2]     (so le o jogo; escreve em SAIDA)
     python3 guardadas.py folha JOGO SAIDA.png [--corpo CHMB1] [--letras S1,S2,CL]    previa sem abrir o jogo: as nove direcoes, em pe, andando e conjurando
"""
import argparse
import collections
import math
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from cobertura_bonecos import BAM, ITM, Jogo  # noqa: E402
from gerar_corpos import grava_bam, le_quadros  # noqa: E402

LISTA = "uvguard.txt"  # conjunto + letras de tudo que tem desenho guardado: a biblioteca so troca o que esta aqui
VISTA = .6       # quanto um passo para o fundo sobe na tela; a altura encolhe para .8
# lugar em volta do corpo, em partes da altura da cabeca: (direita, frente, altura) do meio da arma, para onde o cabo aponta e quanto ela segue a cabeca
COSTAS = ((.02, -.17, .63), (.50, .0, 1.0), .75)
CINTURA = ((-.165, -.07, .40), (-.04, .42, .85), .45)
CINTURA_O = ((.165, -.07, .40), (.04, .42, .85), .45)
ESCUDO = ((.0, -.17, .60), (1.0, .0, .0), .75)  # nas costas so enquanto se conjura; em paz ele fica no braco
FOLGA = .02      # da borda das costas ao meio da arma: o que cada corpo tem de costas se mede (dorso), porque o anao tem o dobro da elfa
FIXOS = {"WQL": ("CHMB",), "WQN": ("CHFB",), "WQM": ("CEMB", "CEFB"), "WQS": ("CDMB", "CDFB", "CIMB", "CIFB")}  # corpos do proprio motor, que nenhum .ini lista
VELHOS = ("WPL", "WPM", "WPS")


ESCUDOS = (12, 41, 47, 49, 53)
PESADA = (17, 21, 22, 25, 26, 29, 30, 44)  # tipos de item: maca, martelo, estrela da manha, machado, cajado, lanca, alabarda, clava


def eixo(m):
    """(meio, direcao, comprimento) dos pontos pintados da arma; sem a sombra, que e a cor 1"""
    y, x = np.nonzero(m > 1)
    if len(x) < 6:
        return None
    p = np.stack([x, y], 1).astype(float)
    c = p.mean(0)
    v = np.linalg.svd(p - c, full_matrices=False)[2][0]
    t = (p - c) @ v
    return c + v * (t.max() + t.min()) / 2, v, float(np.ptp(t)), len(x)


def reta(fontes, cabecas):
    """a arma deitada, cabo para a esquerda, do quadro em que ela aparece mais inteira. fontes: [(quadros, ciclos)]; cabecas: o centro do elmo em cada um"""
    cand = []
    for k, (qs, cic) in enumerate(fontes):
        for i in {n for c in cic for n in c if n < len(qs)}:
            if (e := eixo(qs[i][0])) is not None:
                cand.append((e[2], e[3], k, i, e))
    if not cand:
        return None
    maior = max(c[0] for c in cand)
    _, _, k, i, (c, v, comp, _) = max((x for x in cand if x[0] > .9 * maior), key=lambda x: x[1])
    m, cx, cy = fontes[k][0][i]
    cab = cabecas[k].get(i)
    peito = (np.array(cab) * (1, .7)) if cab else np.array((0., -35.))
    a, b = c - v * comp / 2 - (cx, cy), c + v * comp / 2 - (cx, cy)
    if np.hypot(*(b - peito)) < np.hypot(*(a - peito)):
        v = -v  # o cabo e a ponta que fica perto do corpo
    n = np.array((-v[1], v[0]))
    y, x = np.nonzero(m > 1)
    larg = math.ceil(np.abs((np.stack([x, y], 1) - c) @ n).max()) + 1
    s = 3  # tres vezes maior, para a arma fina nao quebrar ao girar
    w, h = int(comp * s) + 2 * s, 2 * larg * s
    g = np.stack(np.meshgrid((np.arange(w) + .5) / s - w / s / 2, (np.arange(h) + .5) / s - h / s / 2), -1)
    o = np.rint(c + g[..., :1] * v + g[..., 1:] * n).astype(int)
    ok = (o[..., 0] >= 0) & (o[..., 0] < m.shape[1]) & (o[..., 1] >= 0) & (o[..., 1] < m.shape[0])
    r = np.zeros((h, w), np.uint8)
    r[ok] = m[o[..., 1][ok], o[..., 0][ok]]
    r[r == 1] = 0
    return emenda(r), s


def face(qs):
    """o escudo visto de frente: o quadro em que ele aparece maior"""
    m = max((q[0] for q in qs), key=lambda m: int((m > 1).sum()), default=np.zeros((1, 1), np.uint8))
    y, x = np.nonzero(m > 1)
    if len(x) < 6:
        return None
    r = m[y.min():y.max() + 1, x.min():x.max() + 1].copy()
    r[r == 1] = 0
    y, x = np.nonzero(r)
    q = np.stack([x, y], 1) - (x.mean(), y.mean())
    v = np.linalg.svd(q, full_matrices=False)[2]
    if np.ptp(q @ v[0]) > 1.15 * np.ptp(q @ v[1]):  # comprido: no braco ele vai torto, nas costas fica de pe
        a = math.pi / 2 - math.atan2(*(v[0] * (1 if v[0][1] > 0 else -1))[::-1])
        r = girada(r, 1, math.cos(a), math.sin(a))[0]
    return r, 1


def emenda(r):
    """a mao tapa um pedaco do cabo no desenho original: o vao recebe a coluna pintada mais perto, a mais fina das duas bordas"""
    r = r.copy()
    cheia = np.nonzero(r.any(0))[0]
    for a, b in zip(cheia, cheia[1:]):
        if b - a > 1:
            ca, cb = (min((r[:, x] for x in (range(max(a - 3, 0), a + 1) if lado else range(b, min(b + 4, r.shape[1]))) if r[:, x].any()), key=lambda c: (c > 0).sum())
                      for lado in (1, 0))
            r[:, a + 1:b] = (ca if (ca > 0).sum() <= (cb > 0).sum() else cb)[:, None]
    return r


def na_tela(p, d):
    """(direita, frente, altura) -> (x, y da tela, fundo); direcao 0 = para baixo, 4 = para a esquerda, 8 = para cima"""
    a = d * math.pi / 8
    x = -p[0] * math.cos(a) - p[1] * math.sin(a)
    y = -p[0] * math.sin(a) + p[1] * math.cos(a)
    return np.array((x, VISTA * y - p[2])), y


def girada(r, s, dx, dy, encolhe=1.0, pal=None):
    """a arma deitada vira para (dx, dy) = do cabo a ponta, na tela; devolve o quadro com o centro no meio dela.
    Sem pal, cada ponto fica com a cor que mais aparece nele (arma: as cores sao faixas que a tinta troca). Com pal, com a cor do desenho mais perto da media: num icone, a que mais aparece e o contorno preto"""
    h, w = r.shape
    comp = math.hypot(dx, dy) or 1
    v = np.array((dx, dy)) / comp
    n = np.array((-v[1], v[0]))
    cur = max(encolhe, .25)
    R = math.ceil(max(w * cur, h) / s / 2) + 2
    t = 4
    g = np.stack(np.meshgrid((np.arange(2 * R * t) + .5) / t - R, (np.arange(2 * R * t) + .5) / t - R), -1)
    a, b = (g @ v) / cur * s + w / 2, (g @ n) * s + h / 2
    ia, ib = np.floor(a).astype(int), np.floor(b).astype(int)
    ok = (ia >= 0) & (ia < w) & (ib >= 0) & (ib < h)
    o = np.zeros(ia.shape, np.uint8)
    o[ok] = r[ib[ok], ia[ok]]
    bl = o.reshape(2 * R, t, 2 * R, t).transpose(0, 2, 1, 3).reshape(2 * R, 2 * R, t * t)
    fora = np.zeros((2 * R, 2 * R), np.uint8)
    if pal is not None:
        c, usa = np.frombuffer(pal, np.uint8).reshape(256, 4)[:, :3].astype(float), np.unique(r[r > 0])
    for y, x in zip(*np.nonzero((bl > 0).sum(-1) >= t * t * .42)):
        z = bl[y, x][bl[y, x] > 0]
        fora[y, x] = np.bincount(z).argmax() if pal is None else usa[((c[usa] - c[z].mean(0)) ** 2).sum(1).argmin()]
    ys, xs = np.nonzero(fora)
    if not len(ys):
        return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return fora[y0:y1, x0:x1], R - x0, R - y0


def cabeca(q):
    """o centro do elmo em volta do ponto do pe"""
    m, cx, cy = q
    y, x = np.nonzero(m > 1)
    return None if len(x) < 5 else ((x.min() + x.max() + 1) / 2 - cx, (y.min() + y.max() + 1) / 2 - cy)


def fila(*elmos):
    """[[centro da cabeca de cada quadro] por direcao], os grupos do G1, os do CA, o SA e o SX"""
    out = []
    for d in range(9):
        l = []
        for qs, cic in elmos:
            for g in range(len(cic) // 9):
                for n in cic[9 * g + d]:
                    l.append(cabeca(qs[n]) or (l[-1] if l else None))
        cheio = next(x for x in l if x)
        out.append([x or cheio for x in l])
    return out


def fila_velha(e):
    """a fila dos corpos antigos, por direcao de 0 a 15. e: {arquivo: (quadros, ciclos)}"""
    out = []
    for d in range(16):
        lado, l = "E" if d > 9 else "", []
        for qs, cic in (e[m + lado] for m in (("W2",) if d % 2 else ("G1", "CA", "SA", "SX"))):
            for c in cic[d // 2::8]:
                l += [cabeca(qs[n]) or (l[-1] if l else None) for n in c]
        cheio = next((x for x in l if x), (0., -40.))
        out.append([x or cheio for x in l])
    return out


def guardada(r, s, lugar, cabecas, parado, dorso=None):
    """(quadros, ciclos) do GD. parado = onde comeca na fila o grupo de quem esta em pe a vontade, a pose reta (um numero, ou um por direcao); dorso = onde acabam as costas"""
    meio, cabo, segue = lugar
    if dorso is not None and lugar is not CINTURA and lugar is not CINTURA_O:
        meio = (meio[0], -dorso - FOLGA, meio[2])
    parados = parado if isinstance(parado, list) else [parado] * len(cabecas)
    alt = -np.median([c[k][1] for c, k in zip(cabecas, parados)])  # a altura da cabeca deste conjunto
    v = np.array(cabo) / np.linalg.norm(cabo)
    vazio = (np.zeros((1, 1), np.uint8), 0, 0)
    quadros, atras, frente = [vazio], [], []
    for d, parado in enumerate(parados):
        p, _ = na_tela(np.array(meio) * alt, d)
        t, _ = na_tela(np.array((v[0], v[1], v[2] * .8)), d)
        fundo = na_tela(np.array(meio), d)[1]
        # o escudo fica de pe e so estreita conforme a pessoa vira de lado; a arma aponta para onde o cabo manda
        q = girada(r, s, 1, 0, abs(math.cos(d * math.pi / 8))) if lugar is ESCUDO else girada(r, s, -t[0], -t[1], math.hypot(*t))
        base = cabecas[d][parado]
        lista, vistos = [], {}
        for c in cabecas[d]:
            ox, oy = p[0] + (c[0] - base[0]) * segue + base[0], p[1] + (c[1] - base[1]) * segue + (base[1] + alt)
            k = (round(ox), round(oy))
            if k not in vistos:
                vistos[k] = len(quadros)
                quadros.append((q[0], q[1] - k[0], q[2] - k[1]))
            lista.append(vistos[k])
        na_frente = d == 4 or fundo > .02 or (lugar in (CINTURA, CINTURA_O) and d != 8 and fundo > -.12)  # d = 4, de lado: a arma das costas passa por cima da capa
        (frente if na_frente else atras).append(lista)
        (atras if na_frente else frente).append([])
    return quadros, atras + frente


def grava(quadros, ciclos, pal):
    """como o grava_bam, mas o desenho repetido so entra uma vez: aqui a mesma figura serve a dezenas de quadros"""
    b = bytearray(grava_bam([(q[0][:0, :0], 0, 0) for q in quadros], ciclos, pal))
    postos = {}
    for i, (m, cx, cy) in enumerate(quadros):
        t = m.tobytes()
        k = (m.shape, t)
        if k not in postos:
            postos[k] = len(b)
            b += t
        struct.pack_into("<HHhhI", b, 24 + 12 * i, m.shape[1], m.shape[0], cx, cy, postos[k] | 0x80000000)
    return bytes(b)


def tipos(j):
    """letras -> 'costas' ou 'cintura', pela maioria dos itens que as usam (marca de duas maos do item; arco e besta tambem vao nas costas) ou 'escudo'; com '+cabeca', a ponta pesada
    fica para cima (maca, martelo, machado, lanca, alabarda, cajado); espada, adaga, arco, funda e mangual ficam com o cabo para cima"""
    c = collections.defaultdict(collections.Counter)
    for n in j.nomes(ITM):
        b = j.pega(n, ITM)
        l = b[0x22:0x24].decode("latin1").strip("\0 ").upper()
        t = struct.unpack_from("<H", b, 0x1C)[0]
        if len(l) == 2 and t in ESCUDOS:
            c[l]["escudo"] += 1
        elif len(l) == 2 and t in (5, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 29, 30, 44, 57, 69):
            c[l][("costas" if struct.unpack_from("<I", b, 0x18)[0] & 2 or t in (15, 27) else "cintura") + ("+cabeca" if t in PESADA else "")] += 1
    return {l: x.most_common(1)[0][0] for l, x in c.items()}


class Fonte:
    def __init__(self, jogo):
        self.j, self.memo, self.bordas, self.dono, self.jogo = Jogo(jogo, AQUI), {}, {}, None, Path(jogo)
        self.nomes = self.j.nomes(BAM)

    def le(self, n):
        return le_quadros(self.j.pega(n, BAM)) if n in self.nomes else None

    def elmos(self, alt):
        if alt not in self.memo:
            self.memo[alt] = {m: x[:2] for m in ("G1", "CA", "SA", "SX", "A1", "A2", "A3", *(("A4", "G1E", "CAE", "SAE", "SXE", "W2", "W2E") if alt in VELHOS else ())) if (x := self.le(f"{alt}{'H0' if alt in VELHOS else 'H1'}{m}"))}
        return self.memo[alt]

    def fila(self, alt):
        """(centro da cabeca de cada quadro, por direcao; onde comeca o grupo de quem esta em pe, em cada uma)"""
        e = self.elmos(alt)
        if alt in VELHOS:
            return fila_velha(e), [0 if d % 2 else sum(len(c) for c in e["G1E" if d > 9 else "G1"][1][d // 2:16:8]) for d in range(16)]
        return fila(e["G1"], e["CA"], e["SA"], e["SX"]), [sum(len(c) for c in e["G1"][1][d:18:9]) for d in range(9)]

    def corpos(self, alt):
        """os nomes dos corpos que usam este conjunto, sem o numero da armadura"""
        if self.dono is None:
            self.dono = collections.defaultdict(set, {k: set(v) for k, v in FIXOS.items()})
            for p in self.jogo.glob("override/*.ini"):
                x = p.read_text(errors="replace")
                if (h := re.search(r"^height_code *= *(\w+)", x, re.M)) and (r := re.search(r"^resref *= *(\w+)", x, re.M)):
                    self.dono[h[1].upper()].add(r[1].upper())
        return self.dono[alt]

    def dorso(self, alt):
        """onde acabam as costas de quem se ve de lado, a partir da cabeca e em partes da altura dela: a mediana dos corpos do conjunto"""
        if alt not in self.bordas:
            cab, par = self.fila(alt)
            x0, y0 = cab[4][par[4]]
            arq, n = ("G1", 8 * 2 + 2) if alt in VELHOS else ("G12", 9 * 2 + 4)
            l = []
            for nome in sorted(f"{r}{a}{arq}" for r in self.corpos(alt) for a in "1234"):
                x = self.le(nome)
                if x and len(x[1]) > n and x[1][n]:
                    m, cx, cy = x[0][x[1][n][0]]
                    ys = (np.arange(m.shape[0]) - cy) / -y0
                    if len(c := np.nonzero((m[(ys > -.8) & (ys < -.55)] > 1).any(0))[0]):
                        l.append((c.max() + 1 - cx - x0) / -y0)
            self.bordas[alt] = float(np.median(l)) if l else -COSTAS[0][1] - FOLGA
        return self.bordas[alt]

    def em_pe(self, alt, letras):
        """os quadros do escudo com a pessoa em pe a vontade (grupo 2 do G1); nos de golpe ele sai torto, ou o arquivo traz ate uma pessoa inteira (WQLD1A1)"""
        qs, cic = self.le(f"{alt}{letras}G1")[:2]
        n = 8 if alt in VELHOS else 9
        return [qs[i] for c in cic[2 * n:3 * n] for i in c if i < len(qs)]

    def faz(self, alt, letras, lugar):
        """os bytes do GD, ou None se a arma nao tem desenho"""
        e, fontes, cab, pal = self.elmos(alt), [], [], None
        for m in ("G1", "A1", "A2", "A3", "A4"):
            if x := self.le(f"{alt}{letras}{m}"):
                pal = pal or x[2]
                fontes.append(x[:2])
                qs, cic = e.get(m, ([], []))
                cab.append({n: cabeca(qs[c2[i]]) for c1, c2 in zip(x[1], cic) for i, n in enumerate(c1) if i < len(c2)})
        r = None if not fontes else face(self.em_pe(alt, letras)) if lugar == "escudo" else reta(fontes, cab)
        if r is None:
            return None
        r, s = r
        if lugar.endswith("+cabeca") and (r[:, :r.shape[1] // 2] > 0).sum() < (r > 0).sum() / 2:
            r = r[:, ::-1]
        l = ESCUDO if lugar == "escudo" else COSTAS if lugar.startswith("costas") else CINTURA_O if letras.endswith("O") else CINTURA
        return grava(*guardada(r, s, l, *self.fila(alt), self.dorso(alt)), pal)


def pares(f, so=None, letras=None):
    """[(conjunto, letras, lugar)] de tudo que o jogo tem"""
    t = tipos(f.j)
    out = []
    for n in f.nomes:
        if n.upper().startswith("WP") and n.upper()[:3] not in VELHOS:
            continue  # WPT: conjunto pela metade, que nenhum corpo usa
        if (m := re.fullmatch(r"(...)(..)(O?)G1", n.upper())) and m[2] in t and f"{m[1]}{'H0' if m[1] in VELHOS else 'H1'}CA" in f.nomes and (not so or m[1] in so) and (not letras or m[2] in letras):
            out.append((m[1], m[2] + m[3], t[m[2]]))
    return sorted(out)


def folha(f, saida, corpo, letras):
    from PIL import Image, ImageDraw
    import bam_foto
    alt = {"CHM": "WQL", "CHF": "WQN", "CEM": "WQM", "CDM": "WQS"}.get(corpo[:3], "WQL")
    t = tipos(f.j)
    b1, b2 = f.j.pega(corpo + "G11", BAM), f.j.pega(corpo + "G12", BAM)
    bc = f.j.pega(corpo + "CA", BAM)
    lado, linhas = 100, []
    for l in letras:
        gd = f.faz(alt, l, t.get(l[:2], "cintura"))
        linhas += [(l, "andar", b1, 0, 3, 0, gd), (l, "parado", b2, 2, 0, 0, gd), (l, "conjurar", bc, 1, 2, 1, gd)]
    im = Image.new("RGB", (9 * lado, len(linhas) * lado), (90, 110, 90))
    dr = ImageDraw.Draw(im)
    for y, (l, nome, b, grupo, quadro, ca, gd) in enumerate(linhas):
        for d in range(9):
            qs = bam_foto.ciclos(bam_foto.abre(b))
            ate = sum(len(qs[9 * g + d]) for g in range(grupo)) + quadro
            if ca:
                ate += sum(len(c) for c in f.elmos(alt)["G1"][1][d::9])
            cg = bam_foto.ciclos(gd)
            pe = (d * lado + lado // 2, y * lado + 82)

            def poe(arq, n):
                cx, cy = struct.unpack_from("<hh", bam_foto.abre(arq), struct.unpack_from("<I", bam_foto.abre(arq), 12)[0] + 12 * n + 4)
                q = bam_foto.quadro(arq, n)
                im.paste(q, (pe[0] - cx, pe[1] - cy), q)
            if cg[d]:
                poe(gd, cg[d][ate])
            poe(b, qs[9 * grupo + d][quadro])
            if cg[9 + d]:
                poe(gd, cg[9 + d][ate])
        dr.text((2, y * lado + 2), f"{l} {nome}", fill=(255, 255, 0))
    im.resize((im.width * 2, im.height * 2), 0).save(saida)


_F = None


def _abre(jogo):
    global _F
    _F = Fonte(jogo)


def _faz(p):
    return p, _F.faz(*p)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("o_que", choices=("montar", "folha"))
    a.add_argument("jogo")
    a.add_argument("saida", type=Path)
    a.add_argument("--so", type=lambda s: s.split(","))
    a.add_argument("--letras", type=lambda s: s.split(","))
    a.add_argument("--corpo", default="CHMB1")
    a.add_argument("--processos", type=int, default=3)
    a = a.parse_args(argv)
    f = Fonte(a.jogo)
    if a.o_que == "folha":
        folha(f, a.saida, a.corpo, a.letras or ["S1", "S2", "CL"])
        return 0
    a.saida.mkdir(parents=True, exist_ok=True)
    ps, sem = pares(f, a.so, a.letras), []
    with ProcessPoolExecutor(a.processos, initializer=_abre, initargs=(a.jogo,)) as ex:
        for p, b in ex.map(_faz, ps, chunksize=8):
            if b is None:
                sem.append(p[0] + p[1])
                continue
            (a.saida / f"{p[0]}{p[1]}GD.BAM").write_bytes(b)
    (a.saida / LISTA).write_text("".join(f"{x}\n" for x in sorted({p[0] + p[1] for p in ps} - set(sem))), encoding="ascii")
    print(f"{len(ps) - len(sem)} desenhos de arma guardada, {len({p[0] for p in ps})} conjuntos; sem desenho na mao: {len(sem)} {sem[:8]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
