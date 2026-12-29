#!/usr/bin/env python3
"""save_vilao.py - P332: o mesmo save com o protagonista caotico e mau e a equipe com reputacao 1, para rodar as provas de passagem como quem escolheu o mal (29/12/2026)

  python3 save_vilao.py SAVE SAIDA [--reputacao 1]     copia a pasta do save e muda so o BALDUR.gam da copia: reputacao da equipe, e reputacao e alinhamento na ficha do protagonista
  python3 save_vilao.py --ver PASTA                    reputacao e alinhamento em cada save que houver embaixo de PASTA; saida 1 se algum nao for de vilao (a prova teria corrido com outro heroi).
                                                          No Icewind Dale so o alinhamento conta: la a equipe tem outra reputacao, a de quem chega (8 para o caotico e mau), e a da saga volta na volta
As provas (provar_viagem.py, provar_passagem.py) tiram o protagonista do --base: e ele que se troca. Os outros cinco seguem como sao.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

CAOTICO_E_MAU = 0x33


def fichas(g):
    """[(ordem, onde comeca a ficha CRE)] dos membros da equipe"""
    o, n = struct.unpack_from("<II", g, 0x20)
    return sorted((struct.unpack_from("<H", g, o + 0x160 * i + 2)[0], struct.unpack_from("<I", g, o + 0x160 * i + 4)[0]) for i in range(n))


def ler(g):
    """(reputacao da equipe, alinhamento do protagonista)"""
    onde = next(c for ordem, c in fichas(g) if ordem == 0)
    return struct.unpack_from("<I", g, 0x54)[0] / 10, g[onde + 0x27B]


def area(g):
    """onde o protagonista esta. A area do cabecalho (0x40) fica velha: num save ja de volta a saga ela ainda dizia ID1006"""
    o, n = struct.unpack_from("<II", g, 0x20)
    return next(g[o + 0x160 * i + 0x18:o + 0x160 * i + 0x20] for i in range(n) if struct.unpack_from("<H", g, o + 0x160 * i + 2)[0] == 0)


def vilao(g, reputacao=1):
    b = bytearray(g)
    if b[:4] != b"GAME":
        raise ValueError("nao e um BALDUR.gam")
    struct.pack_into("<I", b, 0x54, reputacao * 10)
    onde = next(c for ordem, c in fichas(b) if ordem == 0)
    if b[onde:onde + 4] != b"CRE ":
        raise ValueError("a ficha do protagonista nao esta no save")
    b[onde + 0x44], b[onde + 0x27B] = reputacao * 10, CAOTICO_E_MAU
    return bytes(b)


def gams(pasta):
    return sorted((f for f in Path(pasta).rglob("*") if f.name.lower() == "baldur.gam"), key=lambda f: f.stat().st_mtime)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("save", type=Path, nargs="?")
    ap.add_argument("saida", type=Path, nargs="?")
    ap.add_argument("--reputacao", type=int, default=1)
    ap.add_argument("--ver", type=Path)
    o = ap.parse_args(argv)
    if o.ver:
        ruins = 0
        for f in gams(o.ver):
            rep, al = ler(f.read_bytes())
            vale = area(f.read_bytes())[:2].upper() in (b"ID", b"IW")
            bom = (vale or rep < 4) and al & 15 == 3
            ruins += not bom
            print(f"{f.parent.relative_to(o.ver)}: reputacao {rep:g}, alinhamento {al:#x}{' (no Vale)' if vale else ''}{'' if bom else '   NAO E VILAO'}")
        return int(bool(ruins) or not gams(o.ver))
    if not o.save or not o.saida:
        ap.error("diga SAVE e SAIDA, ou --ver PASTA")
    if o.saida.exists():
        sys.exit(f"ja existe: {o.saida}")
    shutil.copytree(o.save, o.saida)
    f = gams(o.saida)[0]
    f.write_bytes(vilao(f.read_bytes(), o.reputacao))
    print(o.saida, *ler(f.read_bytes()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
