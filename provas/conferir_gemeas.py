#!/usr/bin/env python3
"""conferir_gemeas.py - cada copia UVJ... dos itens do Norte (componente 1970) continua igual ao original? So leitura (pc-linux, 28/12/2026)

Conserto escrito por nome de item, instalado depois do 1970, arruma o original e esquece a copia (duas adagas sumiam no ar). Aqui se compara byte a byte.
Pode diferir: descricao (0x54) e nome de recurso dentro do efeito (a copia tem as magias dela). Preco conta: o componente 2000 baixou o martelo +3 e o +4 por nome (30 e 52) e as copias ficaram a 1830 e 3230. O original sai do proprio itens_do_norte.tph: o bloco cita as versoes do item, e basta a copia bater com uma.
Uso: python3 conferir_gemeas.py JOGO      saida 0 = todas iguais; 1 = diz copia, original e onde
"""
import re
import struct
import sys
from pathlib import Path

import flecha_na_cor as f

TPH = f.EET.parent / "mods/univo_eet/lib/itens_do_norte.tph"


def pares(texto):
    """{copia: [originais possiveis]}"""
    out = {}
    for c, resto in re.findall(r'!Global\("(UVJ\d+)","GLOBAL",99\)(.*?)\nTHEN', texto, re.S):
        out.setdefault(c, set()).update(x.upper() for x in re.findall(r'PartyHasItem\("([^"]+)"', resto))
    return {c: sorted(o) for c, o in out.items()}


def diferente(a, b):
    """[onde] a copia b foge do original a"""
    if len(a) != len(b):
        return ["tamanho"]
    fx = struct.unpack_from("<I", a, 0x6A)[0]
    livre = lambda i: 0x54 <= i < 0x58 or i >= fx and 0x14 <= (i - fx) % 48 < 0x1C  # noqa: E731
    return [hex(i) for i in range(len(a)) if a[i] != b[i] and not livre(i)]


def falhas(j, quem):
    itens, out = set(j.nomes(f.cb.ITM)), []
    for c, originais in sorted(quem.items()):
        if c not in itens:
            out.append(f"{c}: nao existe")
            continue
        b = j.pega(c, f.cb.ITM)
        d = {o: diferente(j.pega(o, f.cb.ITM), b) for o in originais if o in itens}
        if not d or all(d.values()):
            o = min(d, key=lambda x: len(d[x])) if d else "?"
            out.append(f"{c}: difere de {o} em {', '.join(d.get(o, ['nenhum original'])[:6])}")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2 or "-h" in sys.argv:
        sys.exit(print(__doc__) or 2)
    quem = pares(TPH.read_text(encoding="utf-8"))
    ruins = falhas(f.cb.Jogo(Path(sys.argv[1]), f.EET), quem)
    print(*ruins, f"{len(quem)} copias, {len(ruins)} falha(s)", sep="\n")
    sys.exit(bool(ruins) or not quem)
