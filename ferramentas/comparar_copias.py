#!/usr/bin/env python3
"""comparar_copias.py BASE COPIA [--lista EXT] - o que a montagem nova (COPIA) tem de diferente da auditada (BASE), arquivo por arquivo do override, por tipo. So le, ~10 s. Saida 1 = ha nome repetido.

Serve para achar ajuste perdido quando o WeiDU tira e repoe a pilha (28/12: mapa, retratos, criaturas e salvaguardas). Cada diferenca tem de ter motivo: um commit entre as duas montagens.
Numero de texto que mudou de lugar nao conta em .cre, .itm, .spl e .sto quando o texto e o mesmo.
"""
import collections
import os
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_tlk_eet as C  # noqa: E402

REPETIDOS = []
REFS = {".cre": [8, 12, *range(0xA4, 0xA4 + 400, 4)], ".itm": [8, 12, 0x50, 0x54], ".spl": [8, 12, 0x50, 0x54], ".sto": [12]}


def arquivos(j):
    todos = [x for x in os.scandir(j / "override") if x.is_file()]
    out = {x.name.lower(): x.path for x in todos}
    if len(out) != len(todos):  # KONTIK.CRE ao lado de kontik.cre: o jogo le qualquer um dos dois (28/12: 2.314 fichas)
        REPETIDOS.append(f"{j.name}: {len(todos) - len(out)} arquivo(s) com o nome repetido em outra grafia")
    return out


def main(argv):
    a, b = Path(argv[0]), Path(argv[1])
    lista = argv[argv.index("--lista") + 1] if "--lista" in argv else None
    fa, fb = arquivos(a), arquivos(b)
    ta, tb = (C.ler(j / "lang/pt_BR/dialog.tlk")[1] for j in (a, b))

    def mudou(n):
        if os.path.getsize(fa[n]) == os.path.getsize(fb[n]) and os.path.getsize(fa[n]) > 30_000_000:
            return None  # filme e mapa: so o tamanho
        x, y = Path(fa[n]).read_bytes(), Path(fb[n]).read_bytes()
        if x == y:
            return None
        e = os.path.splitext(n)[1]
        if len(x) == len(y) and e in REFS and x[:4] != b"BIFC":
            y = bytearray(y)
            for o in REFS[e]:
                if o + 4 <= len(x):
                    p, q = struct.unpack_from("<I", x, o)[0], struct.unpack_from("<I", y, o)[0]
                    if p != q and p < len(ta) and q < len(tb) and ta[p][1] == tb[q][1]:
                        y[o:o + 4] = x[o:o + 4]
            if x == bytes(y):
                return "texto"
        return "muda"
    comuns = sorted(fa.keys() & fb.keys())
    with ThreadPoolExecutor(8) as ex:
        r = dict(zip(comuns, ex.map(mudou, comuns)))
    c = collections.defaultdict(lambda: collections.defaultdict(list))
    for n, v in r.items():
        if v:
            c[os.path.splitext(n)[1]][v].append(n)
    for rot, s in (("so base", fa.keys() - fb.keys()), ("so nova", fb.keys() - fa.keys())):
        for n in s:
            c[os.path.splitext(n)[1]][rot].append(n)
    for e in sorted(c):
        if lista is None or e == "." + lista:
            print(e, " ".join(f"{k}={len(v)}" for k, v in c[e].items()), "|", *[x for k in ("muda", "so base", "so nova") for x in sorted(c[e][k])][:None if lista else 7])
    print(*REPETIDOS, sep="\n", end="\n" if REPETIDOS else "")
    return 1 if REPETIDOS else 0


if __name__ == "__main__":
    if len(sys.argv) < 3 or "-h" in sys.argv:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1:]))
