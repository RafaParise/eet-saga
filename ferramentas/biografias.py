#!/usr/bin/env python3
"""biografias.py - P360 a P366: as 6 biografias novas (docs/biografias/*.txt) guardam todo fato da antiga, cabem no campo e nao trazem de volta os erros de mundo (so le).
fatos.json = {ficha: [[fato da antiga, trecho da nova onde ele esta]]}. Fontes, nomes e o que mudou: docs/BIOGRAFIAS.md.
Uso: python3 ferramentas/biografias.py     saida 0 = tudo la; 1 = o que falta"""
import json
import re
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent.parent / "docs/biografias"
CABE = 8132  # a maior das antigas, em bytes, que o jogo ja mostrou inteira
ERROS = ("Mithal", "Black Pit", "Pit's", "Subterrâneo", "Spine of the World", "Tempo de Dificuldades", "áurea", "hobbie", "Umber Hulk", "—", "  ")
TODAS = ("Baeloth", "Fossos Negros", "família")
DJINNI = {"OBBLADE"}  # P366: quem captura e Baeloth; Najim so onde ele nao entra, a Fortaleza da Vela


def faltas(textos, fatos):
    for n, pares in fatos.items():
        t = textos.get(n, "")
        yield from (f"{n}: falta {f!r} ({x!r})" for f, x in pares if x not in t)
        yield from (f"{n}: voltou {x!r}" for x in ERROS if x in t)
        yield from (f"{n}: nao diz {x!r}" for x in TODAS if x not in t)
        if ("Najim" in t) != (n in DJINNI):
            yield f"{n}: Najim {'falta' if n in DJINNI else 'nao entra aqui'}"
        if len(t.encode()) > CABE:
            yield f"{n}: {len(t.encode())} bytes, cabem {CABE}"
        yield from (f"{n}: palavra repetida {m[0]!r}" for m in re.finditer(r"(?<!-)\b(\w+) \1\b", t))


def main():
    f = json.loads((PASTA / "fatos.json").read_text(encoding="utf-8"))
    r = list(faltas({p.stem: p.read_text(encoding="utf-8") for p in PASTA.glob("*.txt")}, f))
    print(*r, f"{sum(map(len, f.values()))} fatos em {len(f)} biografias; {len(r)} falta(s)", sep="\n")
    return bool(r)


if __name__ == "__main__":
    sys.exit(main())
