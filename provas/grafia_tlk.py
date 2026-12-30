#!/usr/bin/env python3
"""grafia_tlk.py - P19 da EET: confere as trocas de grafia_tlk.json sobre os textos de uma copia do jogo (parise-linux, 30/12/2026). So le; quem aplica e o corrigir_textos.py da EET.

Uso: python3 grafia_tlk.py COPIA [--ver]        antes de aplicar: cada trecho errado existe? sobra algum depois? --ver mostra cada texto que muda
     python3 grafia_tlk.py COPIA --instalado    depois de aplicar: nenhum trecho errado ficou
As fichas que o Rafael escreveu (P97) nao podem mudar: texto igual a um characters/*.bio da copia reprova se alguma troca o pegar.
Saida 0 = certo; 1 = reprovou; 2 = falta dado
"""
import argparse
import json
import sys
from pathlib import Path

from gerar_itens_iwd2 import ler_tlk

LISTA = Path(__file__).with_name("grafia_tlk.json")


def trocas(arq=LISTA):
    t = [(a, b) for a, b, _ in json.loads(Path(arq).read_text(encoding="utf-8"))["trocas"]]
    ruim = [a for a, b in t if not a or a in b] + [a for i, (a, _) in enumerate(t) if a in [x for x, _ in t[:i]]]
    if ruim:
        raise ValueError(f"troca vazia, repetida ou que se repete sozinha: {ruim}")
    return t


def liso(x):
    return " ".join(x.split())


def fichas(copia):
    """as biografias dele na copia, sem contar espaco e quebra"""
    d = copia / "characters"
    return {liso(p.read_bytes().decode("utf-8", "replace")) for p in d.iterdir() if p.suffix.lower() == ".bio"} if d.is_dir() else set()


def aplicar(textos, pares):
    """(textos novos, {trecho errado: [numeros]}), na ordem da lista, como o corrigir_textos.py"""
    novos, onde = list(textos), {a: [] for a, _ in pares}
    for i, x in enumerate(novos):
        for a, b in pares:
            if a in x:
                x = x.replace(a, b)
                onde[a].append(i)
        novos[i] = x
    return novos, onde


def defeitos(textos, pares, dele=()):
    novos, onde = aplicar(textos, pares)
    ruim = [f"trecho que nao existe no jogo: {a!r}" for a, n in onde.items() if not n]
    ruim += [f"sobrou depois da troca: {a!r}" for a, n in aplicar(novos, pares)[1].items() if n]
    ruim += [f"mexeu em ficha escrita pelo Rafael: {i}" for i, (x, y) in enumerate(zip(textos, novos)) if x != y and liso(x) in dele]
    return ruim, novos


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--ver", action="store_true")
    ap.add_argument("--instalado", action="store_true")
    a = ap.parse_args(argv)
    try:
        pares, textos, dele = trocas(), ler_tlk(a.copia / "lang/pt_BR/dialog.tlk"), fichas(a.copia)
        if not dele:
            raise ValueError("nenhum characters/*.bio na copia: nao da para proteger as fichas dele")
    except (OSError, ValueError) as e:
        print(f"falta dado: {e}", file=sys.stderr)
        return 2
    if a.instalado:
        ruim = [f"ainda no jogo: {x!r} em {n[:5]}" for x, n in aplicar(textos, pares)[1].items() if n]
    else:
        ruim, novos = defeitos(textos, pares, dele)
        mudam = [i for i, (x, y) in enumerate(zip(textos, novos)) if x != y]
        print(f"{len(pares)} trocas, {len(mudam)} textos mudam")
        if a.ver:
            for i in mudam:
                x, y = textos[i].split(), novos[i].split()
                k = next((k for k, (p, q) in enumerate(zip(x, y)) if p != q), 0)
                print(i, " ".join(x[max(0, k - 4):k + 5]), "=>", " ".join(y[max(0, k - 4):k + 5]))
    print("\n".join(ruim) or "certo")
    return 1 if ruim else 0


if __name__ == "__main__":
    sys.exit(main())
