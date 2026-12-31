#!/usr/bin/env python3
"""usadas.py - P185 e P186 da EET: varinha, pocao e pergaminho na mao de quem os usa, com o desenho do proprio icone. Quem mostra e a gestos.so, que so mexe no que se ve.

O corpo toma a pose de arquivos que ele ja tem: varinha = tiro com arco (SA, o braco vai para onde a pessoa olha), pocao = besta (SX, a mao no rosto), pergaminho = conjurar
(CA, as maos juntas no peito). O lugar da mao se mede em cada corpo: um ponto (direita, frente, altura) achado nas direcoes em que o braco se destaca do corpo, e dele saem as 16.
Escreve em SAIDA: UVUSnnnn.bam (um por icone, 16 ciclos = 16 direcoes; o do pergaminho tem mais um, FLUTUA: aberto para quem olha a tela), UVVAZIO.bam (nada: toma o lugar da sombra do corpo antigo quando se desenha o objeto), uvusar.txt (item, desenho, gesto) e uvmaos.bin (por corpo: nome em 8 letras e 3 gestos x 16 direcoes x (x, y)).
Uso: python3 usadas.py montar JOGO SAIDA
     python3 usadas.py faltam JOGO SAIDA          so o que nasceu depois do 2380: as figuras novas e a uvusar.txt inteira, com as linhas delas (componente 2748)
     python3 usadas.py conferir JOGO              saida 0 = todo item que se usa e todo corpo que tem as poses estao nas listas, com o desenho igual ao que sai do icone de agora
     python3 usadas.py comparar JOGO              saida 0 = todo objeto tem o tom do icone dele (LONGE)
     python3 usadas.py folha JOGO SAIDA.png [--corpo CHMB1] [--itens POTN08,SCRL09,WAND02]
"""
import argparse
import re
import struct
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import guardadas as g  # noqa: E402

TIPOS = {35: 0, 9: 1, 11: 2}                       # tipo do item -> gesto
ARQUIVO = ("SA", "SX", "CA")
FICA = ((6, 8, 30), (5, 6, 0))                     # o quadro em que a pose fica, por gesto: corpo novo e corpo antigo (os mesmos do gestos.c)
OLHA = (((2, 3, 4, 5, 6), (3, 4, 5), (3, 4, 5)), ((2, 4, 6), (2, 4, 6), (2, 4, 6)))  # direcoes em que a mao e o ponto mais avancado, por corpo novo e antigo (este so tem as pares)
LADO = 40                                          # todo quadro do objeto tem este tamanho, com o centro no meio: a biblioteca conta com isso
GRANDE = (19, 12, 15)                              # tamanho do objeto na tela, pelo lado maior
FLUTUA, ABERTO = 16, 20                            # P357: o ciclo do pergaminho que flutua, e o tamanho dele
LONGE = 22                                         # diferenca de cor media, de 0 a 255, entre o objeto e o icone; em 29/12 a mediana era 2,0 e a pior 18,7 (SPPR414A)


FLAUTA = ("BRDFLUT",)                                 # tipo varinha, mas se leva a boca
SEM_OBJETO = ("JL#CCLRC", "JL#CFGTR", "JL#CMAGE", "JL#CTHIF")  # o icone e uma roupa inteira: faz o gesto sem nada na mao
MAOS, USAR, VAZIO = "uvmaos.bin", "uvusar.txt", "UVVAZIO.BAM"


def matriz(d):
    """(direita, frente, altura) -> tela"""
    return np.stack([g.na_tela(e, d)[0] for e in np.eye(3)], 1)


def mao(quadros, gesto):
    """(ponto, erro medio em pontos da tela). quadros: {direcao: (matriz, cx, cy)}"""
    alt = max(q[2] for q in quadros.values())
    A, b = [], []
    for d, (m, cx, cy) in quadros.items():
        y, x = np.nonzero(m > 1)
        p = np.stack([x - cx + .5, y - cy + .5], 1)
        p = p[p[:, 1] < -.42 * alt]
        f = g.na_tela((0, 1, 0), d)[0]
        t = p @ (f / np.hypot(*f))
        A.append(matriz(d))
        b.append(p[t > t.max() - 3].mean(0))
    A, b = np.concatenate(A), np.concatenate(b)
    if gesto:
        A = A[:, 1:]  # as duas maos, ou a boca: no meio do corpo
    s = np.linalg.lstsq(A, b, rcond=None)[0]
    return (s if not gesto else np.array((0., *s))), float(np.abs(A @ s - b).mean())


def corpos(f):
    """os corpos que tem as tres poses, sem o fim do nome"""
    return sorted(n[:-2] for n in f.nomes if n.endswith("CA") and not n.startswith("W") and n[:-2] + "SA" in f.nomes and n[:-2] + "SX" in f.nomes)


def pose(f, corpo, gesto, d):
    """(matriz, cx, cy) do corpo na pose, olhando para d (0 a 8 no corpo novo, 0 a 15 e so par no antigo)"""
    velho = corpo + "SAE" in f.nomes
    qs, cic = f.le(corpo + ARQUIVO[gesto] + ("E" if velho and d > 9 else ""))[:2]
    return qs[cic[d // 2 if velho else d][FICA[velho][gesto]]]


def lugares(f, corpo):
    """[3 gestos][16 direcoes] (x, y) do meio do objeto a partir do pe; None = o corpo nao tem figura (sombras)"""
    out = []
    for gesto in range(3):
        q = {d: pose(f, corpo, gesto, d) for d in OLHA[corpo + "SAE" in f.nomes][gesto]}
        if min((x[0] > 1).sum() for x in q.values()) < 50:  # a cor 1 e so sombra
            return None
        p, _ = mao(q, gesto)
        if gesto == 0:
            p = p + (0, GRANDE[0] * .32, GRANDE[0] * .08)  # a mao segura o cabo; o meio da varinha fica adiante
        elif gesto == 1:
            p = p * (1, .62, 1)  # da mao para a boca
        else:
            p = p + (0, -2, 3)  # entre as maos, nao na ponta delas
        out.append([[int(np.clip(round(v), -127, 127)) for v in matriz(d) @ p] for d in range(16)])
    return out


def sem_sombra(m, pal):
    """o icone traz a sombra pintada de preto: sai todo preto que encosta no lado de fora; o de dentro fica"""
    c = np.frombuffer(pal, np.uint8).reshape(256, 4)[:, :3].max(1)
    m = np.pad(np.where(m > 1, m, 0), 1)
    preto, fora = (c[m] < 12) & (m > 0), m == 0
    while True:
        v = fora.copy()
        v[1:] |= fora[:-1]
        v[:-1] |= fora[1:]
        v[:, 1:] |= fora[:, :-1]
        v[:, :-1] |= fora[:, 1:]
        v = fora | (v & preto)
        if (v == fora).all():
            m = np.where(fora, 0, m)
            return m
        fora = v


def forma(ty, m):
    """(desenho deitado, de pe a esquerda; 'aponta' | 'vira' | 'folha')"""
    y, x = np.nonzero(m > 1)
    m = np.where(m[y.min():y.max() + 1, x.min():x.max() + 1] > 1, m[y.min():y.max() + 1, x.min():x.max() + 1], 0)
    c, v, comp, n = g.eixo(m)
    fina = n < .33 * comp * comp  # comprido e fino: varinha ou rolo; o resto e frasco, folha ou pedra
    if ty == 9 or not fina:
        return (m, "folha") if ty == 11 else (np.rot90(m, -1), "vira" if ty == 9 else "aponta")
    if v[1] > 0:
        v = -v
    r = g.girada(m, 1, v[0], -v[1])[0]
    a, b = (r[:, :r.shape[1] // 3] > 0).sum(), (r[:, -(r.shape[1] // 3):] > 0).sum()
    return (r[:, ::-1] if a > b else r), "aponta" if ty == 35 else "rolo"  # a ponta e o lado mais largo


def comprime(c):
    return b"BAMCV1  " + struct.pack("<I", len(c)) + zlib.compress(c, 9)


def objeto(b, ty, gesto):
    """bytes do BAM do objeto na mao, a partir do BAM do icone"""
    qs, cic, pal = g.le_quadros(b)[:3]
    m = max((qs[c[0]][0] for c in cic if c), key=lambda m: m.size)
    limpo = sem_sombra(m, pal)
    r, como = forma(ty, limpo if (limpo > 0).sum() > 40 else m)
    quadros, ciclos = [], []
    for d in range(17 if gesto == TIPOS[11] else 16):
        s = max(r.shape) / (ABERTO if d == FLUTUA else GRANDE[gesto])
        t = {"aponta": (0, 1, .25), "vira": (0, -1, -.35), "folha": (1, 0, 0), "rolo": (1, 0, 0)}[como]
        v = g.na_tela(np.array(t, float), d)[0]
        q = g.girada(r, s, 1, 0, abs(np.cos(d * np.pi / 8)), pal) if como == "folha" else g.girada(r, s, *v, min(1, np.hypot(*v)), pal)
        o = np.zeros((LADO, LADO), np.uint8)
        k = q[0][:LADO, :LADO]
        y, x = (LADO - k.shape[0]) // 2, (LADO - k.shape[1]) // 2
        o[y:y + k.shape[0], x:x + k.shape[1]] = k
        quadros.append((o, LADO // 2, LADO // 2))
        ciclos.append([d])
    return comprime(g.grava(quadros, ciclos, pal))


def distancia(icone, obj):
    """diferenca de cor media (0 a 255) entre o icone, sem a sombra, e o objeto, na media das direcoes"""
    media = lambda m, pal: np.frombuffer(pal, np.uint8).reshape(256, 4)[:, :3][m[m > 1]].astype(float).mean(0)  # noqa: E731
    qs, cic, pal = g.le_quadros(icone)[:3]
    m = max((qs[c[0]][0] for c in cic if c), key=lambda m: m.size)
    limpo = sem_sombra(m, pal)
    a = media(limpo if (limpo > 0).sum() > 40 else m, pal)
    qs, _, pal = g.le_quadros(obj)[:3]
    return float(np.mean([np.abs(media(q[0], pal) - a).mean() for q in qs]))


def comparar(jogo):
    """[(diferenca, icone)] de todo icone, da maior para a menor, lendo o objeto que esta no jogo"""
    f = g.Fonte(jogo)
    ov = {p.name.upper(): p for p in (Path(jogo) / "override").iterdir()}
    dono = dict(l.split()[:2] for l in ov[USAR.upper()].read_text().splitlines())
    return sorted({(round(distancia(f.j.pega(ic, g.BAM), ov[dono[n] + ".BAM"].read_bytes()), 1), ic) for n, ic, _, _ in itens(f) if ic}, reverse=True)


def itens(f):
    """[(item, icone ou '', tipo, gesto)] de tudo que se usa com a mao; so o que tem habilidade"""
    out = []
    for n in sorted(f.j.nomes(g.ITM)):
        b = f.j.pega(n, g.ITM)
        ty = struct.unpack_from("<H", b, 0x1C)[0]
        if ty in TIPOS and struct.unpack_from("<H", b, 0x68)[0]:
            ic = b[0x3A:0x42].split(b"\0")[0].decode("latin1").strip().upper()
            out.append((n, ic if ic in f.nomes and n not in SEM_OBJETO else "", ty, 1 if n.startswith(FLAUTA) else TIPOS[ty]))
    return out


def _um(x):
    jogo, corpo = x
    global _F
    if "_F" not in globals():
        _F = g.Fonte(jogo)
    return corpo, lugares(_F, corpo)


def tudo(jogo):
    """({arquivo: bytes}, [corpos sem figura])"""
    f = g.Fonte(jogo)
    out, nomes, linhas = {VAZIO: comprime(g.grava([(np.zeros((1, 1), np.uint8), 0, 0)], [[0]], bytes(1024)))}, {}, []
    its = itens(f)
    for ic, ty, gesto in sorted({x[1:] for x in its if x[1]}):
        nomes[ic, ty, gesto] = n = f"UVUS{len(nomes):04d}"
        out[n + ".BAM"] = objeto(f.j.pega(ic, g.BAM), ty, gesto)
    for n, ic, ty, gesto in its:
        linhas.append(f"{n} {nomes[ic, ty, gesto] if ic else '-'} {gesto}")
    with ProcessPoolExecutor(3) as ex:
        r = list(ex.map(_um, [(jogo, c) for c in corpos(f)], chunksize=16))
    out[MAOS] = b"".join(c.encode().ljust(8, b"\0") + struct.pack("96b", *np.array(l).ravel()) for c, l in r if l)
    out[USAR] = ("\n".join(linhas) + "\n").encode()
    return out, [c for c, l in r if not l]


def que_faltam(its, lista, desenhar):
    """({arquivo: bytes}, [linhas novas]) so do que nao esta na uvusar.txt de agora; o icone que ja tem figura a reaproveita, e a figura nova segue a numeracao"""
    tem = {x[0]: x[1:] for x in map(str.split, lista.splitlines()) if x}
    num = max([int(f[4:]) for f, _ in tem.values() if f != "-"], default=-1) + 1
    nomes, out, linhas = {(ic, ty, q): tem[n][0] for n, ic, ty, q in its if ic and n in tem and tem[n][0] != "-"}, {}, []
    for n, ic, ty, q in its:
        if n in tem:
            continue
        if ic and (ic, ty, q) not in nomes:
            nomes[ic, ty, q] = f = f"UVUS{num:04d}"
            num += 1
            out[f + ".BAM"] = desenhar(ic, ty, q)
        linhas.append(f"{n} {nomes[ic, ty, q] if ic else '-'} {q}")
    return out, linhas


def faltam(jogo):
    """o que o 2745 criou depois do 2380 (componente 2748); os corpos ja estao medidos"""
    f = g.Fonte(jogo)
    lista = next(p for p in (Path(jogo) / "override").iterdir() if p.name.lower() == USAR).read_text()
    out, linhas = que_faltam(itens(f), lista, lambda ic, ty, q: objeto(f.j.pega(ic, g.BAM), ty, q))
    return {**out, USAR: ("\n".join(sorted(lista.split("\n")[:-1] + linhas)) + "\n").encode()}, linhas


FIGURA = re.compile(r"UVUS\d{4}\.BAM")


def conferir(jogo):
    """[o que falta ou mudou]"""
    certo, _ = tudo(jogo)
    ov = {p.name.upper(): p.read_bytes for p in (Path(jogo) / "override").iterdir()}
    return faltas(certo, ov)


def faltas(certo, ov):
    """a figura vale pelo desenho que o item mostra: o numero dela anda quando um item sai do jogo (2770), e nao e defeito"""
    ler = lambda b: {x[0]: x[1:] for x in map(str.split, b.decode().splitlines()) if x}  # noqa: E731
    ruim = [f"{n}: {'falta' if n.upper() not in ov else 'diferente'}" for n, b in certo.items() if n != USAR and not FIGURA.fullmatch(n) and (n.upper() not in ov or ov[n.upper()]() != b)]
    if USAR.upper() not in ov:
        return ruim + [f"{USAR}: falta"]
    tem, deve = ler(ov[USAR.upper()]()), ler(certo[USAR])
    for item, (fig, gesto) in deve.items():
        f, q = tem.get(item, ("", ""))
        if not f:
            ruim.append(f"{item}: falta em {USAR}")
        elif q != gesto or (f == "-") != (fig == "-"):
            ruim.append(f"{item}: diferente em {USAR}")
        elif fig != "-" and (f + ".BAM" not in ov or ov[f + ".BAM"]() != certo[fig + ".BAM"]):
            ruim.append(f"{item}: {f}.BAM falta ou e outro desenho")
    usadas = {f"{x[0]}.BAM" for x in tem.values()}
    return ruim + [f"{n}: sobra em {USAR}" for n in sorted(tem.keys() - deve.keys())] + [f"{n}: sobra" for n in sorted(ov) if FIGURA.fullmatch(n) and n not in usadas and n not in certo.keys() - {f"{x[0]}.BAM" for x in deve.values()}]


def folha(jogo, saida, corpo, nomes):
    from PIL import Image, ImageDraw
    f = g.Fonte(jogo)
    velho = corpo + "SAE" in f.nomes
    dirs = range(0, 16, 2) if velho else range(9)
    its = {x[0]: x for x in itens(f)}
    L, z = 80, 3
    o = Image.new("RGB", (len(dirs) * L * z, len(nomes) * L * z), (70, 70, 90))
    dr = ImageDraw.Draw(o)
    lug = lugares(f, corpo)
    cor = lambda pal: np.frombuffer(pal, np.uint8).reshape(256, 4)[:, [2, 1, 0]]
    for j, n in enumerate(nomes):
        _, ic, ty, gesto = its[n]
        qs, cic, pal = g.le_quadros(objeto(f.j.pega(ic, g.BAM), ty, gesto))[:3]
        pc = f.le(corpo + ARQUIVO[gesto])[2]
        for i, d in enumerate(dirs):
            t = np.full((L, L, 3), (70, 70, 90), np.uint8)
            dx, dy = lug[gesto][d]
            x = [(pose(f, corpo, gesto, d), pc, 0, 0), (qs[cic[d][0]], pal, dx, dy)]
            for (m, cx, cy), p, ax, ay in x[::-1] if 4 < d < 12 else x:
                ys, xs = np.nonzero(m > 1)
                Y, X = ys - cy + ay + L - 14, xs - cx + ax + L // 2
                ok = (Y >= 0) & (Y < L) & (X >= 0) & (X < L)
                t[Y[ok], X[ok]] = cor(p)[m[ys[ok], xs[ok]]]
            o.paste(Image.fromarray(t).resize((L * z, L * z), 0), (i * L * z, j * L * z))
        dr.text((4, j * L * z + 3), f"{corpo} {n} {ic}", fill="yellow")
    o.save(saida)


def main(a=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("o_que", choices=("montar", "faltam", "conferir", "comparar", "folha"))
    ap.add_argument("jogo")
    ap.add_argument("saida", type=Path, nargs="?")
    ap.add_argument("--corpo", default="CHMB1")
    ap.add_argument("--itens", type=lambda x: x.split(","), default=["POTN08", "SCRL09", "WAND02"])
    a = ap.parse_args(a)
    if a.o_que == "conferir":
        r = conferir(a.jogo)
        print("\n".join(r[:20]))
        print(f"{len(r)} diferenca(s)")
        return 1 if r else 0
    if a.o_que == "comparar":
        r = comparar(a.jogo)
        print(f"{len(r)} icones; diferenca de cor media: mediana {r[len(r) // 2][0]}, pior {r[0][0]} ({r[0][1]}); limite {LONGE}")
        ruim = [x for x in r if x[0] > LONGE]
        print("\n".join(f"{ic}: {n}" for n, ic in ruim))
        return 1 if ruim else 0
    if a.o_que == "folha":
        folha(a.jogo, a.saida, a.corpo, a.itens)
        return 0
    if a.o_que == "faltam":
        out, linhas = faltam(a.jogo)
        a.saida.mkdir(parents=True, exist_ok=True)
        for n, b in out.items():
            (a.saida / n).write_bytes(b)
        print(f"{len(linhas)} item(ns) que faltavam na mao, {len(out) - 1} figura(s) nova(s)", *linhas, sep="; ")
        return 0
    out, sem = tudo(a.jogo)
    a.saida.mkdir(parents=True, exist_ok=True)
    for n, b in out.items():
        (a.saida / n).write_bytes(b)
    print(f"{len(out) - 2} objetos, {out[USAR].count(10)} itens, {len(out[MAOS]) // 104} corpos; sem figura: {', '.join(sem) or 'nenhum'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
