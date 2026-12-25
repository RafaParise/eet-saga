#!/usr/bin/env python3
"""auditar_numeros_absurdos.py - magia ou item com numero de TEXTO gravado no lugar de um valor de efeito, e icone ou aviso que ficou sem numero (so le).

Nasceu da Concha Divina de Ilmater (OHPILM4): o instalador do iwd2_eet gravava em posicao fixa e deu 284411 de resistencia a acido (25/12/2026).
Uso: python3 auditar_numeros_absurdos.py JOGO      saida 0 = nada; 1 = achou
"""
import struct
import sys
from pathlib import Path

import provar_risco as r

a = r.a
# valor pequeno por natureza: atributo, resistencia, CA, jogada de salvamento, vida, pericia... O 1 (ataques) fica fora: o SPSD02 do jogo comprado ja usa -150994945
VALOR = {0, 6, 10, 15, 17, 18, 19, 21, 22, 23, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 44, 49, 54, 59, 73, 84, 85, 86, 87, 88, 89, 90, 91, 92, 97, 166, 173, 191, 278, 284, 285, 286, 287, 288, 289, 325}
GRANDE = 5000


def efeitos(b, item):
    """[(opcode, p1, p2)] de todas as formas e dos globais; nao le alem do fim"""
    o, = struct.unpack_from("<I", b, 0x6A)
    return [struct.unpack_from("<Hxxii", b, z) for z in range(o, len(b) - 47, 48)] if 0 < o < len(b) else []


def absurdos(b, item=False):
    out = {(op, "parametro 1", p1) for op, p1, _ in efeitos(b, item) if op in VALOR and abs(p1) >= GRANDE}
    es = efeitos(b, item)
    if out and any(op == 139 and p1 == 0 for op, p1, _ in es):
        out.add((139, "aviso sem texto", 0))
    if out and any(op == 142 and p2 == 0 for op, _, p2 in es):
        out.add((142, "icone sem numero", 0))
    return sorted(out)


def main(argv=None):
    x = r.af.Feiticos(Path((argv or sys.argv[1:])[0]).resolve())
    n = ruim = 0
    for tipo, ext, marca in ((a.SPL, "SPL", b"SPL "), (a.ITM, "ITM", b"ITM ")):
        for nome in sorted({n for n, t in x.k.r if t == tipo} | {n[:-4] for n in x.k.ov if n.endswith("." + ext)}):
            try:
                b = x.k.pega(nome, tipo)
            except (KeyError, StopIteration, OSError, TypeError):
                continue
            if not b or b[:4] != marca:
                continue
            n += 1
            z = absurdos(b, tipo == a.ITM)
            if z:
                ruim += 1
                print(f"{nome}.{ext} {x.texto(struct.unpack_from('<i', b, 8)[0])}: {z}")
    print(f"{n} arquivos, {ruim} com numero absurdo")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
