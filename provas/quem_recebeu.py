#!/usr/bin/env python3
"""quem_recebeu.py - num save, quem da equipe carrega os efeitos de um feitico, e quais (univo-core, 30/12/2026, Aura Sagrada: quem lanca e quem esta ao lado tem de receber o mesmo).
Uso: python3 quem_recebeu.py SAVE_OU_GAM FEITICO [--iguais N]     --iguais N: saida 0 so com pelo menos N pessoas com o feitico e todas com os mesmos efeitos; 1 = nao; 2 = sem save
"""
import argparse
import struct
import sys
from pathlib import Path

DE_FORA = {146, 206, 318, 321, 324}  # lancar feitico, protecoes contra o proprio feitico e remocao: contas do motor, nao a protecao que a pessoa sente


def txt(b):
    return b.split(b"\0")[0].decode("latin-1")


def equipe(gam):
    """[(lugar, nome da ficha, ficha)]; a tabela do .gam tem 0x160 bytes por pessoa"""
    p, n = struct.unpack_from("<2I", gam, 0x20)
    out = []
    for k in range(n):
        o = p + 0x160 * k
        onde, tam = struct.unpack_from("<2I", gam, o + 4)
        if tam:
            out.append((struct.unpack_from("<H", gam, o + 2)[0], txt(gam[o + 0xC0:o + 0xE0]) or txt(gam[o + 0xC:o + 0x14]), gam[onde:onde + tam]))
    return out


def efeitos(ficha, feitico):
    """[(op, p1, p2, prazo)] dos efeitos que vieram daquele feitico"""
    o, n = struct.unpack_from("<2I", ficha, 0x2C4)
    return [(struct.unpack_from("<I", ficha, z + 8)[0], *struct.unpack_from("<2i", ficha, z + 0x14), struct.unpack_from("<I", ficha, z + 0x20)[0])
            for z in range(o, o + 264 * n, 264) if txt(ficha[z + 0x8C:z + 0x94]).upper() == feitico.upper()]


def sentidos(ef):
    return sorted({(op, a, b) for op, a, b, _ in ef if op not in DE_FORA})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("save", type=Path)
    ap.add_argument("feitico")
    ap.add_argument("--iguais", type=int, default=0)
    a = ap.parse_args(argv)
    gam = next((p for p in ([a.save] if a.save.is_file() else sorted(a.save.glob("*.gam")) if a.save.is_dir() else [])), None)
    if gam is None:
        print("SEM SAVE")
        return 2
    com = []
    for lugar, nome, ficha in equipe(gam.read_bytes()):
        ef = efeitos(ficha, a.feitico)
        print(f"{lugar} {nome or '(sem nome)'}: " + (", ".join(f"{op}({x},{y})" for op, x, y in sentidos(ef)) if ef else "nada"))
        if ef:
            com.append(sentidos(ef))
    return int(bool(a.iguais) and (len(com) < a.iguais or any(c != com[0] for c in com)))


if __name__ == "__main__":
    sys.exit(main())
