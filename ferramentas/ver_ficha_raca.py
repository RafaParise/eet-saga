#!/usr/bin/env python3
"""ver_ficha_raca.py SAVE... - P111: raca, atributos, vida, CA e efeitos de cada pessoa da equipe gravados num save (pasta com BALDUR.gam). So le."""
import struct
import sys
from pathlib import Path


def pessoas(gam):
    o, n = struct.unpack_from("<II", gam, 0x20)
    for i in range(n):
        x = o + 0x160 * i
        c, t = struct.unpack_from("<II", gam, x + 4)
        yield gam[x + 0xC0:x + 0xE0].split(b"\0")[0].decode("utf-8", "replace"), gam[c:c + t]


def resumo(b):
    o, n = struct.unpack_from("<II", b, 0x2C4)
    efs = [struct.unpack_from("<I", b, o + 264 * i + 8)[0] for i in range(n)] if b[0x33] else []
    det = [(op, *struct.unpack_from("<ii", b, o + 264 * i + 0x14), b[o + 264 * i + 0x28:o + 264 * i + 0x30].split(b"\0")[0].decode("latin1")) for i, op in enumerate(efs)]
    k, m = struct.unpack_from("<II", b, 0x2A0)
    io, im = struct.unpack_from("<II", b, 0x2BC)
    me, mn = struct.unpack_from("<II", b, 0x2B0)
    return dict(raca=b[0x272], classe=b[0x273], corpo=hex(struct.unpack_from("<I", b, 0x28)[0]), atributos=[b[0x238], b[0x23C], b[0x23D], b[0x23A], b[0x23B], b[0x23E]], vida=struct.unpack_from("<HH", b, 0x24),
                ca=struct.unpack_from("<hh", b, 0x46), inatas=[b[k + 12 * i:k + 12 * i + 8].split(b"\0")[0].decode("latin1") for i in range(m)], prontas=[r for r, f in ((b[me + 12 * i:me + 12 * i + 8].split(b"\0")[0].decode("latin1"), b[me + 12 * i + 8]) for i in range(mn)) if f & 1 and r.upper().startswith("UV")], itens=[b[io + 20 * i:io + 20 * i + 8].split(b"\0")[0].decode("latin1").upper() for i in range(im)], efeitos=[d for d in det if d[0] not in (7, 337)])


if __name__ == "__main__":
    for s in sys.argv[1:]:
        g = next(p for p in Path(s).iterdir() if p.name.lower() == "baldur.gam").read_bytes()
        for nome, b in pessoas(g):
            print(nome, *(f"  {k}: {v}" for k, v in resumo(b).items()), sep="\n")
