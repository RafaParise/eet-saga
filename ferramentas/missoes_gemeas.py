#!/usr/bin/env python3
"""missoes_gemeas.py - P82, componente 2840: no diario, anotacao que um mod deu a uma segunda missao volta a missao do jogo? (so le; 01/01/2027)

O ui.menu guarda uma dona por anotacao e a ultima ganha: a missao repetida toma a anotacao da verdadeira e nada a fecha.
Uso: python3 missoes_gemeas.py JOGO
Acusa toda missao cujas anotacoes, TODAS, ja eram de outra que veio antes, menos as do jogo comprado (DO_JOGO). Saida 0 = nenhuma; 1 = ha, com os numeros; 2 = sem o bgee.lua.
"""
import re
import sys
from pathlib import Path

DO_JOGO = {(231350, 231319)}  # a Segunda do Dragonspear comprado, igual na base sem mod: nao e defeito de mod


def gemeas(t):
    """[(missao, a dona de antes, as anotacoes)] do texto do bgee.lua"""
    dona, por = {}, {}
    for q, e in re.findall(r"createEntry\s*\(\s*(\d+)\s*,\s*-?\d+\s*,\s*(\d+)", t):
        dona.setdefault(int(e), int(q))
        por.setdefault(int(q), []).append(int(e))
    return [(q, dona[es[0]], es) for q, es in por.items() if all(dona[e] != q for e in es) and (q, dona[es[0]]) not in DO_JOGO]


def main():
    f = Path(sys.argv[1]) / "override/bgee.lua"
    if not f.is_file():
        print(f"{f}: nao existe")
        return 2
    r = gemeas(f.read_text(encoding="utf-8", errors="replace"))
    print(*[f"missao {q} repete as anotacoes {es} da {d}" for q, d, es in r] or ["nenhuma missao repetida no diario"], sep="\n")
    return int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
