#!/usr/bin/env python3
"""conferir_fichas.py - os componentes 650, 660 e 690 so acrescentaram? Compara cada ficha antes e depois (so le).

Falha se algum item sumiu (fora capacete comum que mudou de forma), se magia, poder, vida, nivel, classe ou roteiro existente mudou, ou se a ficha ficou quebrada.
Uso: python3 ferramentas/conferir_fichas.py JOGO_ANTES JOGO_DEPOIS
"""
import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af  # noqa: E402
from gerar_fichas import CAPACETES, TROCAR_CAPACETE  # noqa: E402

FORMAS = set(CAPACETES) | TROCAR_CAPACETE
ROTEIROS = (0x248, 0x250, 0x258, 0x260, 0x268)


def quebrado(d):
    so, io, n = struct.unpack_from("<3I", d, 0x2B8)
    ocupados = [k for k in struct.unpack_from("<38h", d, so) if k >= 0]
    return len(ocupados) != len(set(ocupados)) or any(k >= n for k in ocupados) or io + 20 * n > len(d)


def problemas(a, b):
    """Lista do que se perdeu entre as duas versoes da mesma ficha."""
    fa, fb = af.ler_ficha(a), af.ler_ficha(b)
    ia, ib = collections.Counter(fa["itens"]), collections.Counter(fb["itens"])
    out = [f"sumiu {i}" for i in ia - ib if i not in FORMAS]
    if sum(ia[i] for i in FORMAS) > sum(ib[i] for i in FORMAS):
        out.append("sumiu um capacete")
    if fb["magias"] < fa["magias"]:
        out.append("menos magias")
    if struct.unpack_from("<I", b, 0x1C)[0] < struct.unpack_from("<I", a, 0x1C)[0]:
        out.append("menos ouro")
    if a[0x10:0x1C] != b[0x10:0x1C] or a[0x20:0x248] != b[0x20:0x248] or a[0x270:0x2A0] != b[0x270:0x2A0]:
        out.append("atributos mudaram")
    for o in ROTEIROS:
        r = af.res(a[o:o + 8])
        if r not in ("", "none") and af.res(b[o:o + 8]) != r:
            out.append(f"roteiro {r} trocado")
    if quebrado(b) and not quebrado(a):  # ha ficha do original que ja vem com dois lugares no mesmo item
        out.append("inventario quebrado")
    if struct.unpack_from("<I", a, 0x2C8)[0] != struct.unpack_from("<I", b, 0x2C8)[0]:
        out.append("efeitos mudaram")
    return out


def main(argv=None):
    from lojas_itens import Leitor
    antes, depois = (Leitor(p) for p in (argv or sys.argv[1:])[:2])
    mudadas = ruins = 0
    for n in depois.nomes("cre"):
        a, b = antes.ler(n, "cre"), depois.ler(n, "cre")
        if a == b or a[:8] != b"CRE V1.0":
            continue
        mudadas += 1
        p = problemas(a, b)
        if p:
            ruins += 1
            print(n, "; ".join(p))
    print(f"{mudadas} fichas mudadas, {ruins} com perda")
    return int(bool(ruins) or not mudadas)


if __name__ == "__main__":
    sys.exit(main())
