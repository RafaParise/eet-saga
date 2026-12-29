#!/usr/bin/env python3
"""gatilho_no_meio.py - feitico em que ha efeito depois de um gatilho (232) na mesma habilidade: o que vem depois se perde. (univo-core, 29/12/2026)

Medido em partida com o Frenesi (UVBK01) na 066f0b6: tudo o que vinha depois do primeiro 232, no mesmo alvo, nao entrou na ficha; com os 232 no fim, entrou.
Efeito de outro alvo (1 = quem lanca, 2 = o alvo escolhido) nao se perdeu: so se cobra o do mesmo alvo do gatilho.
So leitura. Uso: python3 gatilho_no_meio.py COPIA     Saida 0 = nenhum; 1 = ha
"""
import struct
import sys
from pathlib import Path


def perdidos(b):
    """[(nivel da habilidade, [efeitos perdidos])]"""
    o, n = struct.unpack_from("<IH", b, 0x64)
    fo, = struct.unpack_from("<I", b, 0x6A)
    out = []
    for h in range(o, o + 40 * n, 40):
        q, i = struct.unpack_from("<HH", b, h + 0x1E)
        es = [struct.unpack_from("<HB", b, fo + 48 * z) for z in range(i, i + q)]
        for k, (op, alvo) in enumerate(es):
            if op == 232:
                fora = [x for x, a in es[k + 1:] if a == alvo]
                if fora:
                    out.append((struct.unpack_from("<H", b, h + 16)[0], fora))
                break
    return out


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    lidos, ruins = 0, 0
    for p in sorted((Path(argv[0]) / "override").iterdir()):
        if p.suffix.lower() == ".spl":
            b = p.read_bytes()
            if b[:4] != b"SPL ":
                continue
            lidos += 1
            r = perdidos(b)
            ruins += bool(r)
            for nivel, fora in r[:1] + r[-1:] * (len(r) > 1):
                print(f"{p.stem.upper()} nivel {nivel}: perde {fora}")
    print(lidos, "feiticos lidos;", ruins, "com efeito depois do gatilho")
    return bool(ruins) or not lidos


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
