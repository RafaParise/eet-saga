#!/usr/bin/env python3
"""palavras_repetidas.py - palavra digitada duas vezes seguidas nos textos pt-BR do jogo ("nao nao sabemos o que e", visto na foto do diario em 27/12/2026)

As trocas ficam em palavras_repetidas.json, na forma do traducao/correcoes_tlk.json da EET: [errado, certo, por que]. Fala repetida de proposito ("O que que tu quer") nao entra.
Uso: python3 palavras_repetidas.py JOGO              confere: 0 = nenhum dos erros da lista no jogo; 1 = sobrou algum; 2 = nao deu para ler
     python3 palavras_repetidas.py JOGO --novas      mostra toda repeticao que a lista nao cobre, para ler a mao (1 s; so le o jogo)
"""
import json
import re
import sys
from pathlib import Path

LISTA = Path(__file__).with_suffix(".json")
FERR = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
RE = re.compile(r"(?<![\w-])([^\W\d]+) (\1)(?![\w-])")


def trocas():
    return json.loads(LISTA.read_text(encoding="utf-8"))["trocas"]


def sobrou(textos, lista):
    """[(numero do texto, trecho errado)]"""
    return [(i, a) for i, s in enumerate(textos) if s for a, _, _ in lista if a in s]


def novas(textos, lista):
    """[(numero, contexto)] das repeticoes que ficam depois de aplicar a lista"""
    out = []
    for i, s in enumerate(textos):
        if not s or not RE.search(s):
            continue
        for a, b, _ in lista:
            s = s.replace(a, b)
        out += [(i, s[max(0, m.start() - 35):m.end() + 30].replace("\n", " ")) for m in RE.finditer(s)]
    return out


def main(a):
    if not a or a[0].startswith("-"):
        print(__doc__)
        return 2
    tlk = Path(a[0]).expanduser() / "lang/pt_BR/dialog.tlk"
    if not tlk.is_file():
        print("sem", tlk)
        return 2
    sys.path.insert(0, str(FERR))
    from lojas_itens import ler_tlk
    t, lista = ler_tlk(tlk), trocas()
    if "--novas" in a:
        for i, c in novas(t, lista):
            print(i, c, sep="\t")
        return 0
    s = sobrou(t, lista)
    for i, x in s:
        print(i, x, sep="\t")
    print(f"{len(s)} texto(s) com palavra repetida, de {len(lista)} trocas")
    return 1 if s else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
