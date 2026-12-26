#!/usr/bin/env python3
"""casas_da_saga.py - casas vazias da saga que servem para a equipe (P234); o jogo so e lido (pc-linux, 26/12/2026)

Serve: lugar fechado, com a marca de poder descansar dentro (bit 0x80 do tipo da area: em cidade, sem ela o jogo manda procurar uma estalagem), porta para a rua,
ninguem morando e algum bau, armario ou gaveta sem tranca nem armadilha. "Dificuldade 100" sem a marca de trancado nao e tranca.
A coluna roteiro mostra o que o roteiro da area cita alem da nota de lugar: casa que parece vazia pode encher (as das Docas ar0321 a ar0324 sao as do Kangaxx).
Uso: python3 casas_da_saga.py JOGO [--json]      saida 0
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

import provar_resistencias

GUARDA = {1: "saco", 2: "bau", 3: "gaveta", 5: "mesa", 6: "estante", 7: "altar", 8: "bacia", 11: "barril", 12: "caixote"}  # tipos de recipiente
txt = lambda b: b.split(b"\0")[0].decode("latin-1")  # noqa: E731


def tipo(a):
    return struct.unpack_from("<H", a, 0x48)[0]


def baus(a):
    """[(nome, tipo)] sem tranca nem armadilha"""
    n, o = struct.unpack_from("<H", a, 0x74)[0], struct.unpack_from("<I", a, 0x70)[0]
    out = []
    for i in range(n):
        c = a[o + 0xC0 * i:o + 0xC0 * (i + 1)]
        if struct.unpack_from("<H", c, 0x24)[0] in GUARDA and not struct.unpack_from("<I", c, 0x28)[0] & 1 and not struct.unpack_from("<H", c, 0x30)[0]:
            out.append((txt(c[:32]), GUARDA[struct.unpack_from("<H", c, 0x24)[0]]))
    return out


def saidas(a):
    """as areas para onde as portas desta levam"""
    n, o = struct.unpack_from("<H", a, 0x5A)[0], struct.unpack_from("<I", a, 0x5C)[0]
    return {txt(a[o + 0xC4 * i + 0x38:o + 0xC4 * i + 0x40]).lower() for i in range(n) if struct.unpack_from("<H", a, o + 0xC4 * i + 0x20)[0] == 2}


def vazias(areas):
    """{area: (ruas, baus, outras portas)} de {area: bytes}"""
    vem = collections.defaultdict(set)
    for n, a in areas.items():
        for x in saidas(a):
            vem[x].add(n)
    out = {}
    for n, a in areas.items():
        ruas = sorted(x for x in vem[n] if tipo(areas[x]) & 1)
        if not tipo(a) & 1 and tipo(a) & 0x80 and not struct.unpack_from("<H", a, 0x58)[0] and ruas and (b := baus(a)):
            out[n] = (ruas, b, sorted(saidas(a) - set(ruas)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", action="store_true")
    o = ap.parse_args(argv)
    le = provar_resistencias.mm.gm.Leitor(o.jogo)
    areas = {n: a for n in le.nomes("are") if (a := le.ler(n, "are"))[:4] == b"AREA"}
    casas = vazias(areas)
    cita = {n: sorted({x.decode("latin-1").lower() for x in re.findall(rb'"([^"\n]{4,40})"', le.ler(txt(areas[n][0x94:0x9C]).lower(), "bcs"))} - {"globaluvlugar", f"{n}enteredarea", n}) for n in casas}
    if o.json:
        print(json.dumps({n: [*v, cita[n]] for n, v in casas.items()}, ensure_ascii=False, indent=1))
        return 0
    for n, (ruas, b, outras) in casas.items():
        print(n, "rua", ",".join(ruas), "| guarda", ", ".join(f"{x} ({t})" for x, t in b), "| outras portas", ",".join(outras) or "-", "| roteiro", ", ".join(cita[n][:4]) or "-")
    print(len(casas), "casas vazias em", len(areas), "areas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
