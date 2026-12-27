#!/usr/bin/env python3
"""areas_calmas.py - P275: areas com armadilha mecanica E magica, da menos hostil para a mais, para a prova do desarme nao virar luta (27/12: o Rayic Gethras matou a equipe em ar0317)

Uso: python3 areas_calmas.py JOGO [--quantas 6]     so le
"""
import argparse
import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402


def tabela(texto):
    """{area: {'m': [nomes], 'g': [nomes]}} do uvarmad.txt"""
    r = collections.defaultdict(lambda: {"m": [], "g": []})
    for x in texto.splitlines():
        p = x.split("\t") if "\t" in x else x.split(None, 2)
        if len(p) >= 3:
            area, tipo, nome = (p[0], p[1], p[2]) if p[1] in "mg" else (p[0], p[2], p[1])
            if tipo in ("m", "g"):
                r[area.lower()][tipo].append(nome)
    return r


def gente(jogo, are):
    """(criaturas, hostis) postas no arquivo da area"""
    o, n = struct.unpack_from("<I", are, 0x54)[0], struct.unpack_from("<H", are, 0x58)[0]
    nomes = [are[o + 0x110 * i + 0x80:o + 0x110 * i + 0x88].split(b"\0")[0].decode("latin-1").lower() for i in range(n)]
    crias = [jogo.ler(x, "cre") for x in nomes]
    return n, sum(1 for c in crias if c and c[0x270] >= 200)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--quantas", type=int, default=6)
    a = ap.parse_args()
    jogo = Leitor(a.jogo)
    por = collections.defaultdict(list)
    for area, t in tabela((a.jogo / "override/uvarmad.txt").read_text(encoding="utf-8", errors="replace")).items():
        are = jogo.ler(area, "are") if t["m"] and t["g"] else None
        if are:
            n, h = gente(jogo, are)
            pontos = struct.unpack_from("<I", are, 0x64)[0]  # pontos de surgimento
            por[area[:2]].append((h + pontos, n, area, t["m"][:3], t["g"][:3]))
    for k, v in sorted(por.items()):
        print(k, len(v), *sorted(v)[:a.quantas], sep="\n  ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
