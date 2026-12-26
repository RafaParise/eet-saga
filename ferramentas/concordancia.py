#!/usr/bin/env python3
"""concordancia.py - P19: artigo que nao concorda com a palavra seguinte ("um arma", "aos passagens"), erro tipico do tradutor local. So le.

Nao usa lista de fora: o genero e o numero de cada palavra saem do proprio jogo, pela maioria dos artigos antes dela. So acusa quando a palavra tem PISO ocorrencias e a maioria passa de CERTEZA.
Uso: python3 ferramentas/concordancia.py JOGO [--de N] [--lista ARQ]     --de N: so as falas de numero N em diante (as dos mods; 0 = todas)   (~20 s)   saida 1 = achou
"""
import argparse
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eet_ptbr import ler_tlk  # noqa: E402

FORMAS = {"ms": "o um do no ao pelo este esse aquele neste nesse deste desse meu teu seu nosso num dum", "fs": "a uma da na à pela esta essa aquela nesta nessa desta dessa minha tua sua nossa numa duma",
          "mp": "os uns dos nos aos pelos estes esses aqueles nestes nesses destes desses meus teus seus nossos", "fp": "as umas das nas às pelas estas essas aquelas nestas nessas destas dessas minhas tuas suas nossas"}
ARTIGO = {a: g for g, s in FORMAS.items() for a in s.split()}
FRACO = {"a", "o", "os", "as", "nos", "à"}  # tambem sao pronome ou preposicao: servem de voto, nunca de acusacao
PAR = re.compile(r"(?<![\w-])(" + "|".join(sorted(ARTIGO, key=len, reverse=True)) + r") ([a-zà-ÿ]{3,})(?![\w-])", re.I)
PISO, CERTEZA = 25, 0.97


def pares(texto):
    for m in PAR.finditer(texto):
        if not (m[2][0].isupper() and not m[2].isupper()):  # nome proprio nao tem genero certo
            yield m[1].lower(), m[2].lower(), m.start()


def generos(textos):
    """{palavra: genero} das que o jogo usa sempre do mesmo jeito"""
    voto = collections.defaultdict(collections.Counter)
    for t in textos:
        for a, p, _ in pares(t):
            voto[p][ARTIGO[a]] += 1
    out = {}
    for p, c in voto.items():
        g, n = c.most_common(1)[0]
        if sum(c.values()) >= PISO and n / sum(c.values()) >= CERTEZA:
            out[p] = g
    return out


def erros(textos, certo):
    """[(numero, trecho, genero certo)]; textos = [(numero, texto)]"""
    return [(i, t[max(0, k - 25):k + 45].replace("\n", " "), certo[p]) for i, t in textos for a, p, k in pares(t) if a not in FRACO and p in certo and ARTIGO[a] != certo[p]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--de", type=int, default=0)
    ap.add_argument("--lista", type=Path)
    a = ap.parse_args(argv)
    lido = ler_tlk(a.jogo / "lang/pt_BR/dialog.tlk")
    textos = [(i, x if isinstance(x, str) else next((y for y in x if isinstance(y, str)), "")) for i, x in (lido.items() if isinstance(lido, dict) else enumerate(lido))]
    certo = generos(t for _, t in textos)
    r = erros([x for x in textos if x[0] >= a.de], certo)
    if a.lista:
        a.lista.write_text("".join(f"{i}\t{g}\t{t}\n" for i, t, g in r), encoding="utf-8")
    for i, t, g in r[:: max(1, len(r) // 25)]:
        print(f"  {i} [{g}] {t}")
    print(f"{len(certo)} palavras com genero certo, {len(r)} artigos que nao concordam em {len({x[0] for x in r})} falas")
    return int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
