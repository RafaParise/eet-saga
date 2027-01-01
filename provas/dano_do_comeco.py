#!/usr/bin/env python3
"""dano_do_comeco.py - P314: quanto cada arma tira do chefe nos primeiros segundos de CADA luta, pelo jogo.log (so le; 01/01/2027)

Por que o comeco: a luta longa dilui tudo (o chefe some, a equipe fica atordoada ou cai), e dividir o dano pela duracao faz a arma que perde devagar parecer fraca.
Serve quando a mais forte tambem perde e o placar de vitorias diz SEM PROVA: a vitoria e rara, o dano se mede em toda luta.
Uso: python3 dano_do_comeco.py CHEFE PASTA... [--segundos 24] [--forte forte]     PASTA = a que tem CHEFE-ARMA-N/jogo.log; varias pastas somam lutas
Saida 0 = nenhuma arma abaixo de 80% da forte; 1 = alguma abaixo; 2 = menos de 6 lutas de alguma arma, ou nenhuma da forte
"""
import argparse
import re
import sys
from pathlib import Path
from statistics import mean

PASSO, MINIMO, PARTE = 2, 6, 0.8  # a prova escreve "UVREF luta" a cada 2 s de jogo


def dano(linhas, nome, segundos):
    """(dano que o chefe levou ate ali, dano que ele resistiu)"""
    golpe = re.compile(rf"{nome}: .+? causou (\d+) de dano em {nome}")
    extra = re.compile(rf"{nome}: Sofreu? (\d+) de dano \w+ de .+?(?: \((\d+) de dano resistido\))?$")
    s = tirou = resistiu = 0
    for x in linhas:
        if "UVREF luta" in x:
            s += PASSO
            if s > segundos:
                break
        if "DIARIO " not in x:
            continue
        x = x.split("DIARIO ", 1)[1].strip()
        if m := golpe.match(x):
            tirou += int(m[1])
        elif m := extra.match(x):
            tirou += int(m[1])
            resistiu += int(m[2] or 0)
    return tirou, resistiu


def ler(pastas, chefe, nome, segundos):
    """{arma: [(dano, resistido) de cada luta]}"""
    out = {}
    for p in pastas:
        for f in sorted(Path(p).glob(f"{chefe}-*-[0-9]*/jogo.log")):
            arma = f.parent.name[len(chefe) + 1:].rsplit("-", 1)[0]
            out.setdefault(arma, []).append(dano(f.read_text(encoding="utf-8", errors="replace").splitlines(), nome, segundos))
    return out


def julgar(tudo, forte="forte"):
    """(saida, linhas)"""
    if len(tudo.get(forte, [])) < MINIMO:
        return 2, [f"SEM PROVA: {len(tudo.get(forte, []))} lutas da {forte}, pede {MINIMO}"]
    base, s, linhas = mean(d for d, _ in tudo[forte]), 0, []
    for arma, v in sorted(tudo.items(), key=lambda z: -mean(d for d, _ in z[1])):
        m = mean(d for d, _ in v)
        diz = "a base" if arma == forte else "SEM PROVA" if len(v) < MINIMO else "ABAIXO" if m < PARTE * base else "certo"
        s = max(s, {"SEM PROVA": 2, "ABAIXO": 1}.get(diz, 0))
        linhas.append(f"{arma:12} {m:5.0f} de dano ({m / base if base else 0:.0%} da {forte}), {mean(r for _, r in v):3.0f} resistidos, {len(v)} lutas, de {min(d for d, _ in v)} a {max(d for d, _ in v)}: {diz}")
    return s, linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("chefe")
    ap.add_argument("pastas", nargs="+", type=Path)
    ap.add_argument("--nome", help="como o diario o chama (padrao: o do chefe com maiuscula)")
    ap.add_argument("--segundos", type=int, default=24)
    ap.add_argument("--forte", default="forte")
    a = ap.parse_args(argv)
    s, linhas = julgar(ler(a.pastas, a.chefe, a.nome or a.chefe.capitalize(), a.segundos), a.forte)
    print(f"{a.chefe}, primeiros {a.segundos} s:", *linhas, sep="\n  ")
    return s


if __name__ == "__main__":
    sys.exit(main())
