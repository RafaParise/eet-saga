#!/usr/bin/env python3
"""gestos_de_conjurar.py - P348 a P350 da EET: que gesto cada magia tem, por quem a lanca, e a conferencia disso. Quem mostra e a gestos.so (gestos/gestos.c, tabela GESTO); aqui se
pergunta ao proprio C, compilado a parte, para a conferencia nunca divergir do que o jogo faz.

Uso: python3 gestos_de_conjurar.py conferir JOGO                       saida 0 = toda magia de sacerdote e de druida tem gesto da familia dela, seja quem for que a lance; todo gesto cabe em todo
                                                                       corpo jogavel; nenhum gesto de sacerdote ou druida e o de um mago; os 8 movimentos originais continuam em uso
     python3 gestos_de_conjurar.py folha JOGO SAIDA.png [--corpo CHMB1] [--direcao 1]    um gesto por linha, 14 momentos: 10 a conjurar e 4 a lancar
     python3 gestos_de_conjurar.py tabela                              as listas, para docs/GESTOS.md
"""
import argparse
import collections
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
FONTE = Path(__file__).resolve().parent / "gestos" / "gestos.c"
TIQUES = 200  # a conjuracao mais longa leva 100
PARECE = .5   # mais que isto do tempo nas mesmas poses = o mesmo gesto para quem olha
FAMILIAS = ("mago", "sacerdote", "druida", "original")
PERGUNTA = r"""
#include "%s"
int main(void) {
    for (int f = 0; f < 4; f++) for (int e = 0; e < 9; e++) if (GESTO[f][e].nome) for (int v = 0; v < 2; v++) for (int l = 0; l < 2; l++) {
        const char *s = GESTO[f][e].lista[v][l];
        int n = quadro_do_gesto(s, -1, 0, 0), g, q;
        printf("G\t%%s\t%%d\t%%d\t%%d\t", GESTO[f][e].nome, v, l, n);
        for (int t = 0; t < (l ? n : %d); t++) quadro_do_gesto(s, t, &g, &q), printf("%%d:%%d ", g, q);
        printf("\t%%s\n", s);
    }
    for (int t = 0; t < 6; t++) for (unsigned p = 0; p < 4; p++) for (int c = 0; c < 256; c++) for (int e = 0; e < 13; e++) for (int s = 0; s < 2; s++) {
        const struct gesto *g = escolhe(t, p << 30, c, e, s);
        printf("E\t%%d\t%%u\t%%d\t%%d\t%%d\t%%s\n", t, p, c, e, s, g ? g->nome : "-");
    }
    return 0;
}
"""


def pergunta():
    """({(nome, corpo antigo, lancar): (tiques da lista, [(grupo, quadro) por tique], lista)}, {(tipo, proibida, classe, escola, sorte): nome ou '-'})"""
    gcc = shutil.which("gcc", path="/usr/bin") or shutil.which("gcc")
    with tempfile.TemporaryDirectory() as d:
        c = Path(d) / "p.c"
        c.write_text(PERGUNTA % (FONTE, TIQUES), encoding="utf-8")
        subprocess.run([gcc, "-O1", "-w", "-o", d + "/p", str(c)], check=True)
        r = subprocess.run([d + "/p"], capture_output=True, text=True, check=True).stdout
    gestos, quem = {}, {}
    for x in (l.split("\t") for l in r.splitlines()):
        if x[0] == "G":
            gestos[x[1], int(x[2]), int(x[3])] = int(x[4]), [tuple(map(int, y.split(":"))) for y in x[5].split()], x[6]
        else:
            quem[tuple(map(int, x[1:6]))] = x[6]
    return gestos, quem


def igual(a, b):
    """de 0 a 1: quanto do tempo os dois gestos passam nas mesmas poses"""
    a, b = collections.Counter(a), collections.Counter(b)
    return sum((a & b).values()) / max(1, min(a.total(), b.total()))


def da_familia(nome):
    return nome.split()[0]


def proprios(gestos):
    """[o que esta errado na tabela]"""
    ruim = []
    for v in (0, 1):
        vistos = {}
        for (n, a, l), (_, passos, _) in gestos.items():
            if a == v:
                vistos.setdefault((l, tuple(passos)), []).append(n)
        for (l, _), ns in vistos.items():
            if not l and len({da_familia(n) for n in ns}) > 1:
                ruim.append(f"corpo {'antigo' if v else 'novo'}: {', '.join(ns)} conjuram igual")
        usados = {g for (n, a, l), (_, passos, _) in gestos.items() if a == v for g, _ in passos}
        ruim += [f"corpo {'antigo' if v else 'novo'}: o movimento {g} do motor nao aparece em gesto nenhum" for g in set(range(8)) - usados]
        conj = {n: p for (n, a, l), (_, p, _) in gestos.items() if a == v and not l}
        for n, p in conj.items():
            for m, q in conj.items():
                if FAMILIAS.index(da_familia(n)) in (1, 2) and da_familia(m) != da_familia(n) and (x := igual(p, q)) > PARECE and (da_familia(m) != "sacerdote" or n > m):
                    ruim.append(f"corpo {'antigo' if v else 'novo'}: {n} parece {m} em {x:.0%} do tempo")
    return ruim


def magias(jogo):
    """(nome, tipo, proibida, escola) de cada magia do jogo"""
    import cobertura_bonecos as cb
    j, spl = cb.Jogo(jogo, Path(__file__).resolve().parent), 0x3EE
    for n in sorted({n for n, t in j.k.r if t == spl} | {n[:-4] for n in j.k.ov if n.endswith(".SPL")}):
        p = j.k.ov.get(n + ".SPL")
        if p:
            b = p.read_bytes()
        else:
            loc = j.k.r[n, spl]
            arq, itens = j.tab.get(loc >> 20) or j._abre(loc >> 20)
            arq.seek(itens[loc & 0x3FFF][0])
            b = arq.read(0x72)
        if len(b) >= 0x72:
            yield n, *struct.unpack_from("<HI", b, 0x1C), b[0x25]


def conferir(jogo):
    """([falta], {gesto: quantas magias})"""
    import guardadas as g
    import usadas
    gestos, quem = pergunta()
    ruim, conta = proprios(gestos), collections.Counter()
    for n, tipo, pro, esc in magias(jogo):
        if tipo not in (1, 2):
            continue
        so_druida = pro >> 30 == 1
        for classe, espera in ((3, "druida" if so_druida else "sacerdote"), (6, "druida" if so_druida else "sacerdote"), (11, "druida"), (12, "druida"), (21, "druida")) if tipo == 2 else ((1, "mago"), (19, "mago"), (5, "mago")):
            for s in (0, 1):
                nome = quem[tipo, pro >> 30, classe, min(esc, 12), s]
                conta[nome] += 1
                if nome == "-" and tipo == 1 and (esc == 0 or esc > 8):
                    continue  # magia sem escola: o sorteio do motor, como sempre
                if da_familia(nome) != espera and not (espera == "mago" and da_familia(nome) == "original"):
                    ruim.append(f"{n}, classe {classe}: {nome}, e devia ser de {espera}")
    f = g.Fonte(jogo)
    for corpo in usadas.corpos(f):
        v = corpo + "SAE" in f.nomes
        por = 8 if v else 9
        for lado in ("", "E") if v else ("",):
            cic = f.le(corpo + "CA" + lado)[1]
            for d in (range(5, 8) if lado else range(5)) if v else range(9):  # o corpo antigo tem o lado esquerdo num arquivo e o direito no E
                falta = {f"{n} {x}:{q}" for (n, a, l), (_, p, _) in gestos.items() if a == v for x, q in set(p) if x * por + d >= len(cic) or not len(cic[x * por + d])}
                if falta and len(cic) >= 8 * por:  # CMNK1 e MSKL1 param no ciclo 62: la a biblioteca deixa o do motor
                    ruim.append(f"{corpo}CA{lado}, direcao {d}: {sorted(falta)[0]} e mais {len(falta) - 1}")
    return ruim, conta


def folha(jogo, saida, corpo, d):
    import numpy as np
    from PIL import Image, ImageDraw
    import guardadas as g
    f = g.Fonte(jogo)
    v = corpo + "SAE" in f.nomes
    gestos = pergunta()[0]
    qs, cic, pal = f.le(corpo + "CA")[:3]
    cor, por = np.frombuffer(pal, np.uint8).reshape(256, 4)[:, [2, 1, 0]], 8 if v else 9
    nomes = [n for n, a, l in gestos if a == v and not l]
    W, H, z = 60, 58, 2
    o = Image.new("RGB", (14 * W * z, len(nomes) * H * z), (70, 70, 90))
    dr = ImageDraw.Draw(o)
    for y, n in enumerate(nomes):
        a, b = gestos[n, v, 0][1], gestos[n, v, 1][1]
        for x, (gr, q) in enumerate([a[6 * i] for i in range(10)] + [b[i * (len(b) - 1) // 3] for i in range(4)]):
            c = cic[gr * por + d]
            m, cx, cy = qs[c[min(q, len(c) - 1)]]
            t = np.full((H, W, 3), (70, 70, 90) if x < 10 else (90, 70, 70), np.uint8)
            ys, xs = np.nonzero(m > 1)
            Y, X = ys - cy + H - 6, xs - cx + W // 2
            ok = (Y >= 0) & (Y < H) & (X >= 0) & (X < W)
            t[Y[ok], X[ok]] = cor[m[ys[ok], xs[ok]]]
            o.paste(Image.fromarray(t).resize((W * z, H * z), 0), (x * W * z, y * H * z))
        dr.text((3, y * H * z + 1), n, fill="yellow")
    o.save(saida)


def main(a=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("o_que", choices=("conferir", "folha", "tabela"))
    ap.add_argument("jogo", nargs="?")
    ap.add_argument("saida", type=Path, nargs="?")
    ap.add_argument("--corpo", default="CHMB1")
    ap.add_argument("--direcao", type=int, default=1)
    a = ap.parse_args(a)
    if a.o_que == "tabela":
        g = pergunta()[0]
        for n in dict.fromkeys(k[0] for k in g):
            print("| " + " | ".join([n] + [g[n, v, l][2].replace("|", "‖") for v in (0, 1) for l in (0, 1)]) + " |")
        return 0
    if a.o_que == "folha":
        folha(a.jogo, a.saida, a.corpo, a.direcao)
        return 0
    r, conta = conferir(a.jogo)
    print("\n".join(r[:20]))
    print("lancamentos possiveis por familia:", dict(collections.Counter({k: sum(n for x, n in conta.items() if da_familia(x) == k) for k in (*FAMILIAS, "-")})))
    print(f"{len(r)} falta(s)")
    return 1 if r else 0


if __name__ == "__main__":
    sys.exit(main())
