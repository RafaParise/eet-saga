#!/usr/bin/env python3
"""Quanto tempo o piloto leva para beber depois de cair abaixo do limiar: separa piloto lento de golpe forte.

  python3 reacao_do_gole.py --vida 152 [--limiar 50] [--cura 27] PASTA_DE_LUTA...

Poucos goles nao provam piloto ruim: conte so o tempo em que ele PODIA beber. Cada linha: segundo em que passou do limiar e quanto levou
para beber, ou "sem gole" e quanto viveu. A vida e estimada pelo dano e pelos goles; cura de poder e de item nao entra (erra para o lado de
acusar o piloto). 01/01/2027: no Belhifet ele bebia em 0 a 2 s e morria um ou dois golpes depois. So le. Saida 2 = pasta sem registro."""
import argparse
import re
import sys
from pathlib import Path


def reacoes(linhas, quem, vida, limiar=50, cura=27):
    """[(segundo em que ficou abaixo, segundos ate beber, True)] ou [(..., segundos ate morrer ou acabar, False)]"""
    t = desde = None
    resta, out = vida, []
    for l in linhas:
        if m := re.search(r"UVQGIRO,m_nValue=(\d+)", l):
            t = int(m[1]) / 15  # 15 passos do jogo por segundo
            continue
        if t is None or "UVREF" not in l:
            continue
        fala = l.partition(f"DIARIO {quem}: ")[2].strip()
        if m := re.match(r"Sofreu (\d+) de dano", fala):
            resta -= int(m[1])
        elif fala == "*Bebe.*":
            if desde is not None:
                out.append((desde, t - desde, True))
                desde = None
            resta = min(vida, resta + cura)
        elif fala == "Morreu" or re.search(r"UVREF (VENCEU|DERROTA|TEMPO)", l):
            break
        if desde is None and resta * 100 < vida * limiar:
            desde = t
    if desde is not None:
        out.append((desde, t - desde, False))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lutas", nargs="+", type=Path)
    ap.add_argument("--vida", type=int, required=True, help="a vida cheia dele, com o bonus de Constituicao")
    ap.add_argument("--limiar", type=int, default=50)
    ap.add_argument("--cura", type=int, default=27)
    ap.add_argument("--quem", default="Abdel")
    a = ap.parse_args(argv)
    falta = 0
    for p in a.lutas:
        f = p / "jogo.log"
        if not f.is_file():
            falta = 2
            print(f"{p.name}: sem jogo.log")
            continue
        r = reacoes(f.read_text(encoding="utf-8", errors="replace").splitlines(), a.quem, a.vida, a.limiar, a.cura)
        print(f"{p.name}: " + (", ".join(f"{d:.0f}s bebeu em {n:.0f}s" if b else f"{d:.0f}s SEM GOLE por {n:.0f}s" for d, n, b in r) or "nunca ficou abaixo"))
    return falta


if __name__ == "__main__":
    sys.exit(main())
