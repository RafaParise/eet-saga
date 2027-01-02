#!/usr/bin/env python3
"""itens_fora_da_curva.py - P340: que item vestido (ou municao) vence EM TUDO boa parte dos outros do mesmo lugar do corpo, no momento em que aparece (so le).

E o itens_dominados.py do parise-linux ao contrario: la se procura quem perde, aqui quem ganha de muitos, sem olhar o preco. Rival = item magico do mesmo lugar, que alguma classe comum usa e que ja apareceu ate ali; vencer = igual ou melhor
em cada efeito e melhor em algum, para alguma classe. Acima de LIMITE dos rivais, o item esta fora da curva. As armas tem conta propria (armas_fora_da_curva.py).
NAO ve um numero unico enorme num item que tem tambem um defeito: ele nao vence ninguem em tudo.
Uso: python3 ferramentas/itens_fora_da_curva.py JOGO [--limite 0.334] [--topo 3]      so em copia sem o Luth; saida 1 = ha item acima do limite
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from de_fora import traz  # noqa: E402

i = traz("itens_dominados")

LIMITE = 0.334


def acima(itens):
    """{lugar: [(parte, vencidos, rivais, item)]}, do maior ao menor"""
    g, out = defaultdict(list), {}
    for x in itens:
        if x["magico"] and not x["maldito"] and not i.sem_efeito(x):
            g[x["lugar"]].append(x)
    for lugar, v in g.items():
        out[lugar] = []
        for b in v:
            rivais, vence = set(), set()
            for a in v:
                if a["nome"] == b["nome"] or a["momento"] > b["momento"] or not (cs := set(a["classes"]) & set(b["classes"])):
                    continue
                rivais.add(a["nome"])
                if any(i.melhor(a, b, c) for c in cs):
                    vence.add(a["nome"])
            out[lugar].append((len(vence) / max(1, len(rivais)), len(vence), len(rivais), b))
        out[lugar].sort(key=lambda z: (-z[0], z[3]["arq"]))
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--limite", type=float, default=LIMITE)
    a.add_argument("--topo", type=int, default=3)
    a = a.parse_args(argv)
    fora = 0
    for lugar, v in sorted(acima(i.medir(a.jogo)).items()):
        n = sum(z[0] > a.limite for z in v)
        fora += n
        print(f"{lugar}: {len(v)} lidos, {n} acima de {100 * a.limite:.0f}%")
        for parte, q, r, b in v[:max(n, a.topo)]:
            print(f"  {'FORA' if parte > a.limite else '    '} {100 * parte:3.0f}% ({q} de {r})  momento {b['momento']:2} {b['arq']:9}{b['nome'][:44]:45}{b['preco']} po")
    print(f"{fora} item(ns) acima do limite")
    return int(bool(fora))


if __name__ == "__main__":
    raise SystemExit(main())
