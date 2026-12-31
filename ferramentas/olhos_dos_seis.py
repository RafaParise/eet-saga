#!/usr/bin/env python3
"""olhos_dos_seis.py - P369: os olhos acesos dos seis, no corpo em jogo e no boneco do inventario.

O jogo pinta o corpo por faixas (pele, cabelo, roupa) e escurece com a hora do dia; os numeros 2 e 3 da paleta ficam de fora das duas coisas
(CVidPalette::RealizeRange). O olho pintado com o numero 2 sai sempre na cor dele, tambem a noite: por isso parece aceso.
Cada um dos seis ganha um corpo SO dele (copia do que ja usa), entao ninguem mais do mundo tem os olhos.
  olhos_dos_seis.py folha JOGO PASTA      folhas para olhar, nada instalado
  olhos_dos_seis.py contar JOGO           quantos quadros de frente, de pe, ficaram com e sem olho; 0 = menos de 10% sem em cada pessoa (~20 s). Quem cai fecha os olhos
  olhos_dos_seis.py gerar JOGO --mod PASTA   grava PASTA/olhos (corpos, bonecos, .ini e a tabela das maos): o que o componente 2700 instala. Sai dos arquivos do jogo: nunca vai ao git
  olhos_dos_seis.py conferir JOGO         depois de instalar: 0 = as seis fichas com o corpo proprio, os 24 bonecos com olhos, e mais ninguem com esses corpos
A cor chega pela biblioteca olhos/olhos.c, que o lancador poe no jogo com o 2700; sem ela o olho sai preto.
"""
import argparse
import math
import shutil
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cabecas  # noqa: E402
import gerar_corpos as gc  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

ACESO = 2  # numero da paleta que o motor nao repinta
# ficha: (quem, corpo 1 a 3, corpo 4, figura, elmos do conjunto, raio da cabeca, cor dos olhos na biografia)
SEIS = {
    "OBBLADE": ("Rafael", "CEMT", "CEMT", "CEMT", "WQM", 4.4, (90, 190, 255)),
    "OCTOTEMI": ("Elowen", "CEFB", "CEFC", "CEFC", "WQM", 4.2, (70, 255, 90)),
    "ODSHADOW": ("Valkyrja", "ZGFT", "ZGFT", "CGFT", "WFS", 5.0, (190, 100, 255)),
    "OEPRIEST": ("Astrid", "CDFB", "CDFC", "CDFC", "WQS", 4.6, (255, 200, 40)),
    "OFSORCER": ("Kaira", "CIFB", "CIFC", "CIFC", "WQS", 4.4, (235, 245, 255)),
    "OGBERSER": ("Bodil", "ZHFB", "ZHFF", "COFF", "WHN", 5.3, (255, 40, 30)),
}
# numero do corpo de cada um: o motor tira dele a classe (0x0f00: 0 clerigo, 1 guerreiro, 2 mago, 3 ladrao), o sexo (0x10) e a raca (0x0f); so o 0xE0 e nosso. Os mesmos em olhos.c
NUMERO = {"OBBLADE": 0x63E1, "OCTOTEMI": 0x60F1, "ODSHADOW": 0x63F4, "OEPRIEST": 0x60F2, "OFSORCER": 0x62F3, "OGBERSER": 0x61F5}
MOLDE = {"OBBLADE": 0x6301, "OCTOTEMI": 0x6011, "ODSHADOW": 0x6314, "OEPRIEST": 0x6012, "OFSORCER": 0x6213, "OGBERSER": 0x6115}  # o corpo que cada um usa; o 0x5301 do Rafael e o 0x6301 tem os mesmos desenhos
# os olhos na figura da mochila, marcados a mao: (colunas do olho esquerdo, do direito, linha) a partir do ponto de apoio da figura; [armaduras 1 a 3, armadura 4]
FIGURA = {"OBBLADE": (((58, 59), (63, 64), 34), ((59, 60), (64, 65), 33)), "OCTOTEMI": (((59, 60), (63, 64), 33),) * 2, "ODSHADOW": (((57, 58), (63, 64), 44),) * 2,
          "OEPRIEST": (((57, 58), (63, 64), 44),) * 2, "OFSORCER": (((57, 58), (62, 63), 44),) * 2, "OGBERSER": (((55, 56), (61, 62), 27),) * 2}
OLHO = (.38, .86, .12)
PELE = range(4 + 12 * cabecas.PELE, 16 + 12 * cabecas.PELE)


def no_plano(direcao, raio, giro, abre=OLHO[0]):
    """[(x, y)] dos olhos que a camera ve, com o centro da cabeca em (0, 0); a mesma conta de cabecas.desenho"""
    a, g = math.radians(22.5 * direcao), math.radians(giro)
    sa, ca, sc, cc = math.sin(a), math.cos(a), math.sin(cabecas.CAMERA), math.cos(cabecas.CAMERA)
    out = []
    for lado in (-1, 1):
        x, y, z = lado * abre, OLHO[1], OLHO[2]
        if x * sa * cc + y * ca * cc + z * sc < .25:  # do outro lado da cabeca
            continue
        u, v = x * ca - y * sa, -x * sa * sc - y * ca * sc + z * cc
        u, v = u * math.cos(g) + v * math.sin(g), -u * math.sin(g) + v * math.cos(g)
        out.append((u * raio, -v * raio))
    return out


def acende(quadro, elmo, direcao, raio):
    """(quadro com os olhos, quantos). O elmo do jogo diz onde a cabeca esta; quem esta caido fica de olho fechado"""
    m, cx, cy = quadro
    onde = gc.lugar_da_cabeca(elmo) if m.size > 4 else None
    if not onde:
        return quadro, 0
    hx, hy, _ = onde
    yy, xx = np.nonzero(m > 3)
    if abs(math.degrees(math.atan2(hx - (xx.mean() - cx), yy.mean() - cy - hy))) >= 50:
        return quadro, 0
    pele = (m >= PELE[0]) & (m <= PELE[-1])
    alvo = [(x + hx + cx, y + hy + cy) for x, y in no_plano(direcao, raio, 0, OLHO[0] if raio >= 5 else .3)]
    postos = []
    py, px = np.nonzero(m == PELE[-1])  # cabeca das racas novas: o olho ja vem desenhado, no tom mais escuro da pele
    for x, y in alvo:
        longe = np.hypot(px - x, (py - y) * .8)
        certo = [i for i in np.argsort(longe) if longe[i] <= 3 and all(abs(px[i] - a) > 1 for a, _ in postos)] if raio >= 5 else []
        if certo:
            postos.append((int(px[certo[0]]), int(py[certo[0]])))
    if not postos:
        for x, y in alvo:
            linhas = []
            for c in sorted(range(round(x) - 1, round(x) + 2), key=lambda c: abs(c - x)):  # noqa: B023
                if not 0 <= c < m.shape[1]:
                    continue
                de, ate = max(0, round(y - raio)), min(m.shape[0], round(y + 1.8 * raio))
                topo = next((k for k in range(de, ate) if pele[k, c] and pele[k:k + 3, c].sum() >= 2), None)
                if topo is not None and all(abs(c - a) > 1 for a, _ in linhas + postos):
                    linhas.append((c, topo + (pele[topo:topo + 4, c].sum() >= 3)))
                    break
            postos += linhas
        if len(postos) == 2:  # os dois na mesma altura
            baixo = max(k for _, k in postos)
            postos = [(c, baixo if m[baixo, c] > 3 else k) for c, k in postos]
    if not postos:
        return quadro, 0
    m = m.copy()
    for x, y in postos:
        m[y, x] = ACESO
    return (m, cx, cy), len(postos)


def limpa(m):
    """o original ja usa o 2 em quadro vazio de um ponto e em raros pontos soltos: sem isto acenderiam"""
    if m.size <= 4:
        return np.where(m == ACESO, 0, m).astype(np.uint8)
    if not (m == ACESO).any():
        return m
    m = m.copy()
    for y, x in zip(*np.nonzero(m == ACESO)):
        perto = [v for v in m[max(0, y - 1):y + 2, max(0, x - 1):x + 2].ravel() if v > 3]
        m[y, x] = max(set(perto), key=perto.count) if perto else 0
    return m


def corpo(l, ficha, nivel, resto):
    """(quadros com olhos, ciclos, paleta com a cor deles, [olhos por quadro], direcoes)"""
    _, base, alto, _, conjunto, raio, cor = SEIS[ficha]
    qs, cic, pal, _ = gc.le_quadros(l.ler(f"{alto if nivel == 4 else base}{nivel}{resto}", "bam"))
    es, ce, _, _ = gc.le_quadros(l.ler(f"{conjunto}H0{gc.mov_do_elmo(resto)}", "bam"))
    qs = [(limpa(m), cx, cy) for m, cx, cy in qs]
    dirs, elmo = gc.direcoes(cic), gc.par_do_elmo(cic, ce)
    feitos = [acende(q, es[elmo[i]], dirs[i], raio) if i in elmo else (q, 0) for i, q in enumerate(qs)]
    pal = pal[:4 * ACESO] + bytes((cor[2], cor[1], cor[0], 0)) + pal[4 * ACESO + 4:]
    return [q for q, _ in feitos], cic, pal, [n for _, n in feitos], dirs


def movimentos(l, ficha, nivel):
    pre = (SEIS[ficha][2] if nivel == 4 else SEIS[ficha][1]).lower() + str(nivel)
    return sorted(x[5:].upper() for x in l.nomes("bam") if x.lower().startswith(pre) and not x.lower().endswith("inv"))


def figura(l, ficha, nivel):
    """(quadros, ciclos, paleta) do boneco da mochila com os olhos"""
    qs, cic, pal, _ = gc.le_quadros(l.ler(f"{SEIS[ficha][3]}{nivel}INV", "bam"))
    qs = [(limpa(m).copy(), cx, cy) for m, cx, cy in qs]
    esq, dir_, linha = FIGURA[ficha][nivel == 4]
    m, cx, cy = qs[cic[0][0]]  # o ciclo tem o alto e a parte de baixo do corpo; a cabeca esta no primeiro
    for x in esq + dir_:
        if m[linha + cy, x + cx] < 4:
            raise SystemExit(f"{ficha} {nivel}: o olho caiu fora do rosto")
        m[linha + cy, x + cx] = ACESO
    cor = SEIS[ficha][6]
    return qs, cic, pal[:4 * ACESO] + bytes((cor[2], cor[1], cor[0], 0)) + pal[4 * ACESO + 4:]


def novo_nome(ficha):
    """tres letras; a quarta e a da armadura, e o motor a troca tambem no nome da figura da mochila"""
    return f"UO{list(SEIS).index(ficha) + 1}"


def aperta(b):
    return b"BAMCV1  " + struct.pack("<I", len(b)) + zlib.compress(b, 9)


def _corpo_pronto(x):
    jogo, ficha, nivel, saida = x
    l = Leitor(jogo)
    for resto in movimentos(l, ficha, nivel):
        q, c, p, _, _ = corpo(l, ficha, nivel, resto)
        (saida / f"{novo_nome(ficha)}B{nivel}{resto}.bam".lower()).write_bytes(aperta(gc.grava_bam(q, c, p)))
    q, c, p = figura(l, ficha, nivel)
    (saida / f"{novo_nome(ficha)}B{nivel}INV.bam".lower()).write_bytes(aperta(gc.grava_bam(q, c, p)))


def gerar(jogo, mod):
    import gerar_aparencias as g  # noqa: PLC0415
    from concurrent.futures import ProcessPoolExecutor  # noqa: PLC0415
    l, saida = Leitor(jogo), Path(mod) / "olhos"
    shutil.rmtree(saida, ignore_errors=True)
    saida.mkdir(parents=True)
    with ProcessPoolExecutor(4) as p:
        list(p.map(_corpo_pronto, [(jogo, f, n, saida) for f in SEIS for n in (1, 2, 3, 4)]))
    f = g.Fonte(jogo, corpos=False)
    for ficha in SEIS:
        n = novo_nome(ficha)
        t = g.troca(f.ini(MOLDE[ficha]), resref=n + "B", resref_paperdoll=n + "B", resref_armor_base="B", resref_armor_specific="B")
        (saida / f"{NUMERO[ficha]:04x}.ini").write_text(f"// {SEIS[ficha][0]}, com os olhos acesos (olhos_dos_seis.py)\n" + t.split("\n", 1)[1], encoding="latin1")
    maos = next((x for x in (Path(jogo) / "override").iterdir() if x.name.lower() == "uvmaos.bin"), None)
    if maos:  # onde fica a mao em cada corpo (gestos.py): o corpo novo tem a do antigo
        b = maos.read_bytes()
        t = {b[i:i + 8].rstrip(b"\0").decode(): b[i + 8:i + 104] for i in range(0, len(b), 104)}
        t = {k: v for k, v in t.items() if not k.startswith("UO")}
        for ficha, x in SEIS.items():
            for nivel in (1, 2, 3, 4):
                if v := t.get(f"{x[2] if nivel == 4 else x[1]}{nivel}"):
                    t[f"{novo_nome(ficha)}B{nivel}"] = v
        (saida / "uvmaos.bin").write_bytes(b"".join(k.encode().ljust(8, b"\0") + v for k, v in sorted(t.items())))
    n = sum(1 for _ in saida.glob("*.bam"))
    print(f"{n} desenhos, {sum(x.stat().st_size for x in saida.iterdir()) / 1e6:.1f} MB em {saida}")
    return int(n != sum(len(movimentos(l, x, k)) + 1 for x in SEIS for k in (1, 2, 3, 4)))


def conferir(jogo):
    """[o que falta]"""
    l, ruim = Leitor(jogo), []
    for ficha in SEIS:
        x = next((x for x in (Path(jogo) / "characters").iterdir() if x.name.upper() == ficha + ".CHR"), None)
        b = x.read_bytes() if x else b""
        n = struct.unpack_from("<I", b, struct.unpack_from("<I", b, 0x28)[0] + 0x28)[0] if b else 0
        if n != NUMERO[ficha]:
            ruim.append(f"{SEIS[ficha][0]}: a ficha usa o corpo {n:#x}, e nao {NUMERO[ficha]:#x}")
        for nivel in (1, 2, 3, 4):
            for resto, minimo in (("INV", 4), ("G1", 1), ("A1", 1)):
                d = l.ler(f"{novo_nome(ficha)}B{nivel}{resto}", "bam")
                if not d or sum(int((m == ACESO).sum()) for m, _, _ in gc.le_quadros(d)[0]) < minimo:
                    ruim.append(f"{SEIS[ficha][0]}: {resto} da armadura {nivel} sem olhos")
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if d and len(d) > 0x2C and struct.unpack_from("<I", d, 0x28)[0] in NUMERO.values():
            ruim.append(f"{c}: criatura do mundo com o corpo de um dos seis")
    return ruim


def pinta(m, pal):
    """cinza em tudo, menos nos olhos: a cor de verdade do corpo so o jogo sabe"""
    p = np.frombuffer(pal, np.uint8).reshape(256, 4)[:, [2, 1, 0]].copy()
    fica = p[ACESO].copy()
    p[:] = (p @ np.array([.3, .59, .11]) * .75)[:, None].astype(np.uint8)
    p[ACESO] = fica
    return Image.fromarray(np.dstack([p[m], np.where(m > 1, 255, 0).astype(np.uint8)]), "RGBA")


def folha(l, pasta):
    """cabeca de perto, cinco direcoes, varios quadros de cada movimento"""
    pasta.mkdir(parents=True, exist_ok=True)
    casos = [("G1", 9, 0), ("G1", 9, 6), ("G11", 0, 0), ("G11", 0, 5), ("G12", 18, 0), ("A1", 0, 2), ("A1", 0, 7), ("CA", 0, 5), ("SA", 0, 3)]
    for ficha in SEIS:
        tela = Image.new("RGB", (5 * 130, len(casos) * 104), (60, 70, 80))
        elmos = SEIS[ficha][4]
        for y, (resto, c0, q0) in enumerate(casos):
            qs, cic, pal, _, _ = corpo(l, ficha, 2, resto)
            es, ce, _, _ = gc.le_quadros(l.ler(f"{elmos}H0{gc.mov_do_elmo(resto)}", "bam"))
            for d in range(5):
                if c0 + d >= len(cic) or len(cic[c0 + d]) <= q0:
                    continue
                (m, cx, cy), onde = qs[cic[c0 + d][q0]], gc.lugar_da_cabeca(es[ce[c0 + d][q0]])
                if onde and m.size > 4:
                    x, z = round(onde[0] + cx), round(onde[1] + cy)
                    im = pinta(m, pal).crop((x - 8, z - 4, x + 8, z + 9)).resize((128, 104), 0)
                    tela.paste(im, (d * 130, y * 104), im)
        tela.save(pasta / f"{ficha}.png")


def caido(quadro, resto):
    """deitado: mais largo que alto (morto, dormindo, levantando)"""
    yy, xx = np.nonzero(quadro[0] > 3)
    return resto.startswith("G1") and (len(xx) < 60 or np.ptp(xx) > .85 * np.ptp(yy))


def contar(l):
    ruim = 0
    for ficha, x in SEIS.items():
        com, sem, onde = 0, 0, {}
        for nivel in (1, 2, 3, 4):
            for resto in movimentos(l, ficha, nivel):
                qs, cic, _, n, dirs = corpo(l, ficha, nivel, resto)
                for q in {q for c in cic for q in c}:
                    if dirs.get(q, 9) <= 2 and qs[q][0].size > 4 and not caido(qs[q], resto):
                        com, sem = com + (n[q] > 0), sem + (n[q] == 0)
                        if not n[q]:
                            onde[resto] = onde.get(resto, 0) + 1
        print(f"{x[0]}: {com} quadros de frente com olho, {sem} sem ({100 * sem / max(1, com + sem):.1f}%) {onde}", flush=True)
        ruim += sem * 10 > com + sem
    return int(ruim > 0)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modo", choices=("folha", "contar", "gerar", "conferir"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--mod", type=Path)
    a = ap.parse_args(argv)
    if a.modo == "gerar":
        return gerar(a.jogo, a.mod)
    if a.modo == "conferir":
        ruim = conferir(a.jogo)
        print(*ruim, f"{len(ruim)} falta(s)", sep="\n")
        return int(bool(ruim))
    l = Leitor(a.jogo)
    return folha(l, a.pasta) if a.modo == "folha" else contar(l)


if __name__ == "__main__":
    sys.exit(main())
