#!/usr/bin/env python3
"""elmos_iguais.py - P129 da EET: o elmo e o bordão do boneco do mapa iguais, em forma e em parte de cor, ao ícone e à figura do inventário.

O NostalgiaPack 30 pôs as figuras do BG1 no inventário; os corpos novos seguiram com o boneco do BG2, que em 7 desenhos é OUTRO objeto. Nada é desenhado aqui:
  H0 H1 H3 H4 H5  corpo novo: o elmo do BG1 (WP?) na mesma direção, pregado no casco do H0 daquele quadro (caindo, a queda dele no mesmo instante)
  H2              corpo do BG1: o elmo de asas do BG2, que é o do ícone e o da figura; o do BG1 tinha galhos
  H5              o casco vai para a parte "armadura", a da figura; no BG1 o mapa usava "metal"
  H2 novo         a parte "couro", que a figura não tem, vira "armadura"
  QS              o cajado inteiro vai para a parte "couro", como na figura e no corpo do BG1
  raças novas     o da altura de origem na escala da raça, com a tabela RACAS e o escala() do gerar_corpos.py da EET
Lê o jogo e escreve só na pasta dada (fora do git: é arte do jogo comprado). Vai DEPOIS do refazer da aparência e do chapeu_antigo; troca arquivo que existe.
Uso: python3 elmos_iguais.py JOGO SAIDA [--folha PNG]     Saída 0 = tudo gerado com encaixe médio >= 0,6; 1 = algum abaixo; 2 = uso errado"""
import argparse
import concurrent.futures
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path.home() / "Projetos/univo-unificado/entregas-eet"))
import chapeu_antigo as ch
from estocada_antiga import Bam, escrever, leitor

FONTE = {"WQL": "WPL", "WQN": "WPL", "WQM": "WPM", "WQS": "WPS"}
ELMOS = ("H0", "H1", "H3", "H4", "H5")
METAL, MENOR, COURO, ARMADURA = 0, 1, 4, 5
TROCA = {"H5": {METAL: ARMADURA}, "H2": {COURO: ARMADURA, MENOR: ARMADURA}, "QS": dict.fromkeys((0, 1, 2, 3, 5, 6), COURO)}
MINIMO = 0.6
NADA = (np.zeros((1, 1), np.uint8), 0, 0)


def tabela(troca):
    """índice de cor -> índice de cor, levando uma parte pintável para outra no mesmo tom. As faixas misturadas (88 em diante) vão pela parte principal"""
    import cor_e_figura as cf
    t = np.arange(256, dtype=np.uint8)
    for i in range(4, 256):
        p, tom = cf.parte(i)
        if p in troca and (i < 184):
            t[i] = 4 + 12 * troca[p] + tom
    return t


def repinta(b, troca):
    """o mesmo BAM com as partes trocadas; lugar, tamanho e ordem dos quadros não mudam"""
    t = tabela(troca)
    t[b.transp] = b.transp
    return escrever([(t[q], cx, cy) for q, cx, cy in b.quadros], b.ciclos, b.paleta, b.transp)


def direcao(c):
    """ciclo do corpo novo (9 direções de sul a norte) -> direção do corpo do BG1 (5)"""
    return (c % 9 + 1) // 2


def pose(ler, de, w, mov, d, fracao):
    """(casco do H0, pontos do elmo) do BG1 na direção d: em pé, o quadro em que menos coisa cobre a cabeça; caindo, o do mesmo instante"""
    m = mov if mov in ("SA", "SX") else "A1"
    h0, e = ler(f"{de}H0{m}"), ler(f"{de}{w}{m}")
    a, b = h0.ciclos[d], e.ciclos[d]
    t = round(fracao * (len(a) - 1)) if m != "A1" else max(range(min(len(a), len(b))), key=lambda i: (len(h0.pontos(a[i])[0]) + len(e.pontos(b[i])[0]), -i))
    return ch.casco(h0.pontos(a[t])), e.pontos(b[min(t, len(b) - 1)])


def grade(p, o, n):
    g = np.zeros((n, n), bool)
    y, x = p[0] - o[0], p[1] - o[1]
    c = (y >= 0) & (x >= 0) & (y < n) & (x < n)
    g[y[c], x[c]] = True
    return g


def coberto(p, cheio, alcance=12):
    """O braço cobre parte da cabeça: (dy, dx, escondidos) da cabeça inteira que melhor contém o que se vê; None quando não encaixa (cabeça virada).
    escondidos = os pontos da cabeça inteira que o jogo não mostra neste quadro"""
    lado = 100
    o = int(p[0].mean()) - lado // 2, int(p[1].mean()) - lado // 2
    vista, gorda = grade(p, o, lado), ch.engorda(grade(p, o, lado))
    tons = np.full((lado, lado), -99)
    tons[p[0] - o[0], p[1] - o[1]] = p[2]
    cy, cx = round(p[0].mean() - cheio[0].mean()), round(p[1].mean() - cheio[1].mean())

    def nota(dy, dx):  # quanto do que se vê cabe na cabeça inteira; no empate, quantos pontos têm o mesmo tom
        y, x = cheio[0] + dy - o[0], cheio[1] + dx - o[1]
        v = int(vista[y, x].sum())
        return v + int(np.maximum(0, 2 - np.abs(tons[y, x] - cheio[2].astype(int))).sum()), v
    _, v, _, dy, dx = max((*nota(cy + a, cx + b), -abs(a) - abs(b), cy + a, cx + b) for a in range(-alcance, alcance + 1) for b in range(-alcance, alcance + 1))
    if v < 0.7 * len(p[0]):
        return None
    y, x = cheio[0] + dy, cheio[1] + dx
    some = ~gorda[y - o[0], x - o[1]]
    return dy, dx, set(zip(y[some].tolist(), x[some].tolist()))


def novo(ler, w, h, mov):
    """(BAM, encaixe médio, pior) do elmo do BG1 no corpo novo"""
    de, para = FONTE[h], ler(f"{h}H0{mov}")
    velho = ler(f"{h}{w}{mov}")
    if not (para and velho):
        return None
    pal, onde, achados, qs = ler(f"{de}{w}A1"), {}, {}, []
    ereto, cheios = ler(f"{h}H0A1"), {}
    for d in range(9):  # a cabeça inteira de cada direção: o quadro do golpe em que menos coisa a cobre
        k = max(ereto.ciclos[d], key=lambda k: len(ereto.pontos(k)[0]))
        cheios[d] = ereto.pontos(k)
    for c, seq in enumerate(para.ciclos):
        for t, k in enumerate(seq):
            onde.setdefault(k, (c, t, t / max(len(seq) - 1, 1)))
    for k in range(len(para.quadros)):
        todo, (c, t, fracao) = para.pontos(k), onde.get(k, (0, 0, 0))  # a cabeça inteira: de perfil, a parte "armadura" do BG2 é só a nuca
        if len(todo[0]) < 6:
            continue
        x, y = pose(ler, de, w, mov, direcao(c), fracao)
        cheio = cheios[c % 9]
        if mov not in ("SA", "SX") and len(todo[0]) < 0.8 * len(cheio[0]) and (r := coberto(todo, cheio)):
            v, dy, dx = ch.forma(cheio, x, no_topo=True)
            dy, dx = dy + r[0], dx + r[1]
            fica = np.array([(a + dy, b + dx) not in r[2] for a, b in zip(y[0].tolist(), y[1].tolist())], bool)
            achados[k] = (c, t, tuple(q[fica] for q in y), v, dy, dx)
            continue
        v, dy, dx = ch.forma(todo, x, no_topo=True)
        if v < MINIMO and mov not in ("SA", "SX"):  # cabeça virada: o topo do casco não é mais o topo; vale o meio da cabeça deste quadro
            _, dy, dx = ch.forma(cheio, x, no_topo=True)
            dy, dx = dy + round(todo[0].mean() - cheio[0].mean()), dx + round(todo[1].mean() - cheio[1].mean())
        achados[k] = (c, t, y, v, dy, dx)
    for k in range(len(para.quadros)):
        if k not in achados:
            qs.append((np.full((1, 1), pal.transp, np.uint8), 0, 0))
            continue
        _c, _t, y, _v, dy, dx = achados[k]
        qs.append(ch.quadro(y, dy, dx, pal.transp))
    notas = [a[3] for a in achados.values()] or [0]
    return escrever(qs, para.ciclos, pal.paleta, pal.transp), float(np.mean(notas)), min(notas)


def asas(ler, h, mov):
    """o elmo de asas do BG2 no corpo do BG1, no lugar do de galhos"""
    alvo = f"{h}H2{mov}"
    r = ler(alvo) and ch.velho(lambda n: None if n == alvo else ler(n), "H2", h, mov, ler("WQLH2A1"))
    return r or None


def uma(args):
    jogo, w, h = args
    ler, r = leitor(jogo), {}
    if w == "H2":
        r = {f"{h}H2{m}": asas(ler, h, m) for m in ch.MOV_VELHO} if h in ch.VELHOS else {f"{h}H2{m}": (escrever(b.quadros, b.ciclos, b.paleta, b.transp), 1.0, 1.0) for m in ch.MOV_NOVO if (b := ler(f"{h}H2{m}"))}
    elif h in FONTE:
        r = {f"{h}{w}{m}": novo(ler, w, h, m) for m in ch.MOV_NOVO}
    elif w == "H5":  # o próprio H5 do BG1, só para a parte de cor virar a da figura
        r = {f"{h}H5{m}": (escrever(b.quadros, b.ciclos, b.paleta, b.transp), 1.0, 1.0) for m in ch.MOV_VELHO if (b := ler(f"{h}H5{m}"))}
    r = {n: x for n, x in r.items() if x}
    return {n: (repinta(Bam(d), TROCA[w]), m, p) if w in TROCA else (d, m, p) for n, (d, m, p) in r.items()}


def compacta(d):
    """BAMC, que o motor lê igual: a pasta cai de 360 MB para uns 30"""
    return b"BAMCV1  " + struct.pack("<I", len(d)) + zlib.compress(d, 6)


def ja_aplicado(jogo):
    """o elmo H0 do BG2 tem a parte "couro"; o do BG1, não. Gerar por cima do já trocado mediria a cabeça pelo elmo errado"""
    b = leitor(jogo)("WQLH0G1")
    return b is None or not any(((q >= 52) & (q < 64)).any() for q, _, _ in b.quadros)


def gerar(jogo):
    pares = [(jogo, w, h) for w in (*ELMOS, "H2") for h in (*FONTE, *(ch.VELHOS if w in ("H2", "H5") else ()))]
    r = {}
    with concurrent.futures.ProcessPoolExecutor(5) as ex:
        for x in ex.map(uma, pares):
            r |= x
    return r


def uma_raca(args):
    import gerar_corpos as gc
    jogo, (base, conjunto, sx, sy), feitos = args
    ler, r = leitor(jogo), {}
    for n0, (d, _m, _p) in feitos.items():
        n = conjunto + n0[3:]
        if ler(n):
            qs, ciclos, pal, _ = gc.le_quadros(d)
            olha = [b for b in (ler(n), ler(f"{conjunto}H0{n[5:]}")) if b]
            some = {k for k in range(len(qs)) if not any(len(b.pontos(k)[0]) for b in olha)}  # cabeça que sumiu na escala da raça continua sumida
            r[n] = (gc.grava_bam([gc.escala(*(NADA if k in some else q), sx, sy) for k, q in enumerate(qs)], ciclos, pal), 1.0, 1.0)
    return r


def das_racas(jogo, feitos):
    """os elmos nas alturas das raças novas, da altura de origem já consertada; só onde o jogo tem o arquivo"""
    import gerar_corpos as gc
    r = {}
    with concurrent.futures.ProcessPoolExecutor(5) as ex:
        for x in ex.map(uma_raca, [(jogo, tuple(x[3:7]), {n: f for n, f in feitos.items() if n[:3] == x[3]}) for x in gc.RACAS.values()]):
            r |= x
    return r


def bordoes(jogo):
    """o cajado de todas as alturas, novas e do BG1, com uma parte de cor só"""
    import gerar_corpos as gc
    ler, r = leitor(jogo), {}
    alturas = (*FONTE, *ch.VELHOS, *(x[4] for x in gc.RACAS.values()))
    for n in [f"{h}QS{m}{e}" for h in alturas for m in ("A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "CA", "G1", "SA", "SS", "SX", "W2") for e in ("", "E")]:
        if b := ler(n):
            r[n] = (repinta(b, TROCA["QS"]), 1.0, 1.0)
    return r


def folha(ler, feitos, png):
    """por linha, um corpo; por direção, antes e depois"""
    from PIL import Image
    casos = [(w, *x) for w in (*ELMOS, "H2") for x in (("WQL", "CHMB1", "A1"), ("WQN", "CHFB1", "G1"), ("WQM", "CEFB1", "CA"), ("WQS", "CDMB1", "A7"), ("WQL", "CHMB1", "SA"))]
    casos += [("H2", "WPL", "QHMF1", "A1"), ("H2", "WPS", "QDMF1", "G1"), ("H5", "WPM", "QEMF1", "A1"), ("QS", "WQL", "CHMB1", "A2"), ("QS", "WPL", "QHMF1", "A2"), ("H0", "WHL", "ZHMB1", "A1"), ("H4", "WNV", "ZNFB1", "G1"), ("H1", "WJJ", "ZKFB1", "A1")]
    lado, z = 72, 2
    im = Image.new("RGB", (10 * lado, len(casos) * lado), (90, 110, 90))
    px = im.load()

    def por(b, k, x0, y0):
        for y, x, i in zip(*(v.tolist() for v in b.pontos(k))):
            a, c = x0 + lado // 2 + x, y0 + lado - 14 + y
            if x0 <= a < x0 + lado and y0 <= c < y0 + lado:
                px[a, c] = (b.paleta[4 * i + 2], b.paleta[4 * i + 1], b.paleta[4 * i])
    for li, (w, h, corpo, mov) in enumerate(casos):
        n = f"{h}{w}{mov}"
        for i, c in enumerate((0, 1, 2, 3, 4) if h in ch.VELHOS else (0, 2, 4, 6, 8)):
            for j, b in enumerate((ler(n), Bam(feitos[n][0]) if n in feitos else None)):
                for x in (ler(corpo + mov), b):
                    if x and c < len(x.ciclos) and x.ciclos[c]:
                        por(x, x.ciclos[c][min(6, len(x.ciclos[c]) - 1)], (2 * i + j) * lado, li * lado)
    im.resize((im.width * z, im.height * z), Image.NEAREST).save(png)


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("jogo", type=Path)
    ap.add_argument("saida", type=Path)
    ap.add_argument("--folha", type=Path)
    ap.add_argument("--ja-aplicado", action="store_true", help="só responde: 0 = este jogo já tem os elmos trocados; 1 = ainda não")
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        ap.error("o jogo não tem chitin.key")
    if a.ja_aplicado:
        return int(not ja_aplicado(a.jogo))
    if ja_aplicado(a.jogo):
        ap.error("este jogo já tem os elmos trocados (ou não tem o WQLH0G1): desinstale o componente antes de gerar")
    feitos = gerar(a.jogo)
    feitos |= das_racas(a.jogo, feitos) | bordoes(a.jogo)
    a.saida.mkdir(parents=True, exist_ok=True)
    for n, (d, _m, _p) in feitos.items():
        (a.saida / f"{n}.BAM").write_bytes(compacta(d))
    grupos = {}
    for n, (_d, m, p) in feitos.items():
        grupos.setdefault(n[:5], []).append((m, p))
    for g, x in sorted(grupos.items()):
        if g[:3] in FONTE or g[:3] in ch.VELHOS:
            print(f"{g} {len(x):2} arquivos, encaixe médio {np.mean([m for m, _ in x]):.2f}, pior quadro {min(p for _, p in x):.2f}")
    ruins = sorted(n for n, (_d, m, _p) in feitos.items() if m < MINIMO)
    print(f"{len(feitos)} arquivos em {len({n[:3] for n in feitos})} alturas; abaixo de {MINIMO}: {ruins}")
    if a.folha:
        folha(leitor(a.jogo), feitos, a.folha)
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
