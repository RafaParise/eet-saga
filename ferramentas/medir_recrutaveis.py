#!/usr/bin/env python3
"""medir_recrutaveis.py - P26: todo recrutavel tem arma de perto e a distancia, +2 ao menos, e pericia nelas? (so le o jogo; 24/12/2026)

Recrutavel = nome de roteiro que esta no pdialog.2da; olha TODAS as fichas dele (o BG2 tem uma por faixa de experiencia).
Uso: python3 ferramentas/medir_recrutaveis.py JOGO [--tudo]     saida 1 = algum abaixo do pedido
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, ler_itm, res  # noqa: E402

FORA = {"idiot01", "ttxan", "ttbran", "ttimoen", "ttjaheir", "ttminsc"}  # do tutorial e de teste
# tem o nome de roteiro de um recrutavel e nunca entra na equipe: corpo, urso do Cernd, Imoen do sonho, copia do doppelganger e o Sarevok inimigo.
# O 850 dava funda e espada +2 a eles (achado B1 do Duet, 27/12/2026)
NAO_ENTRA = {"aerbod01", "bdshimoe", "cebear01", "cernd13b", "imoendrm", "sarev1", "sarevo", "sarevo2"}


EXCECOES = [(r"wilson.*", "Wilson e um urso: luta com as garras e nao segura arma"),
            (r"bdcaela.*", "Caelar anda com a equipe so no fim do Dragonspear e a historia a leva: fica como o original"),
            (r"e\d\d|a", "copia inimiga dentro do Black Pits ou de ilusao: nao entra na equipe"), (r".*dead", "cadaver")]


def armas(l, itens):
    """[(tipo 1 perto | 2 distancia | 4 lancador, encantamento, pericia, arquivo)]"""
    out = []
    for i in itens:
        d = l.ler(i, "itm")
        if d[:4] != b"ITM " or len(d) < 0x72:
            continue
        o, n = struct.unpack_from("<IH", d, 0x64)
        tipos = {d[o + 56 * k] for k in range(n) if d[o + 56 * k + 2] == 1}  # so golpe que ocupa a vaga de arma
        for t in tipos & {1, 2, 4}:
            out.append((t, struct.unpack_from("<I", d, 0x60)[0], d[0x31], i))
    return out


def pessoas(l):
    """nome de roteiro de todo recrutavel"""
    return {x[0].lower() for x in map(str.split, l.ler("pdialog", "2da").decode("latin-1").splitlines()[3:]) if x} - FORA


def fichas(l):
    """[(recrutavel, arquivo, itens, {pericia: estrelas})]"""
    quem = pessoas(l)
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if c in NAO_ENTRA or d[:8] != b"CRE V1.0" or res(d[0x280:0x2A0]) not in quem:
            continue
        o, n = struct.unpack_from("<II", d, 0x2BC)
        itens = [res(d[o + 20 * k:o + 20 * k + 8]) for k in range(n)]
        # pericias do EE: efeitos 233 (V2: 264 bytes; opcode em 8, estrelas em 20, qual em 24; V1: 48 bytes)
        v2, eo, eq = d[0x33], *struct.unpack_from("<II", d, 0x2C4)
        per = {}
        for k in range(eq):
            p = eo + (264 if v2 else 48) * k
            op, a, b = (struct.unpack_from("<I", d, p + 8)[0], *struct.unpack_from("<ii", d, p + 20)) if v2 else (struct.unpack_from("<H", d, p)[0], *struct.unpack_from("<ii", d, p + 4))
            if op == 233:
                per[b] = max(per.get(b, 0), a & 7)
        yield res(d[0x280:0x2A0]), c, itens, per


def falhas(ar, per):
    f = []
    for nome, tipos in (("perto", {1}), ("distancia", {2, 4})):
        x = [a for a in ar if a[0] in tipos]
        if not x:
            f.append(f"sem arma: {nome}")
        else:
            if max(a[1] for a in x) < 2:
                f.append(f"{nome} so +{max(a[1] for a in x)}")
            if not any(per.get(a[2], 0) for a in x):
                f.append(f"sem pericia: {nome}")
    return f


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--tudo", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    por = {}
    for q, c, itens, per in fichas(l):
        if any(re.fullmatch(r, c) for r, _m in EXCECOES):
            continue
        por.setdefault(q, []).append((c, falhas(armas(l, itens), per)))
    ruins = {q: [(c, f) for c, f in v if f] for q, v in por.items()}
    ruins = {q: v for q, v in ruins.items() if v}
    print(f"{len(por)} recrutaveis, {sum(map(len, por.values()))} fichas; abaixo do pedido: {len(ruins)} recrutaveis, {sum(map(len, ruins.values()))} fichas")
    for q, v in sorted(ruins.items()):
        print(f"  {q:<9} {len(v)}/{len(por[q])}: {v[0][0]} {'; '.join(v[0][1])}" + (f" | {' '.join(c for c, _ in v)}" if a.tudo else ""))
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
