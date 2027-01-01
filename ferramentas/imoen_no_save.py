#!/usr/bin/env python3
"""imoen_no_save.py - onde estao as criaturas de um nome dentro de um save (.gam e as areas do .SAV), e que variaveis proprias levam (01/01/2027)

Nasceu da Imoen do epilogo do Siege: duas criaturas IMOEN2 no mesmo save, uma no palacio e outra sem area. So leitura.
Uso: python3 ferramentas/imoen_no_save.py PASTA_DO_SAVE [PASTA ...] [--nome imoen2]       Saida 0 = achou em todos; 1 = algum save sem ninguem com esse nome.
"""
import argparse
import struct
import sys
import zlib
from pathlib import Path


def palavra(b, o, n=8):
    return b[o:o + n].split(b"\0")[0].decode("latin1")


def proprias(cre):
    """{variavel: valor} guardadas na criatura (efeito 187, formato de 264 bytes)"""
    onde, n = struct.unpack_from("<II", cre, 0x2C4)
    if cre[0x33] != 1:
        return {}
    efeitos = (cre[onde + 264 * k:onde + 264 * (k + 1)] for k in range(n))
    return {palavra(e, 0xA0, 32): struct.unpack_from("<I", e, 0x14)[0] for e in efeitos if struct.unpack_from("<I", e, 8)[0] == 187}


def criatura(cre):
    return {"nome": palavra(cre, 0x280, 32).lower(), "roteiro": palavra(cre, 0x248), "conversa": palavra(cre, 0x2CC), "proprias": proprias(cre)}


def no_gam(b):
    for lista, o in (("equipe", 0x20), ("fora da equipe", 0x30)):
        at, n = struct.unpack_from("<II", b, o)
        for r in range(at, at + 352 * n, 352):
            cre, tam = struct.unpack_from("<II", b, r + 4)
            if tam >= 0x2D4:
                yield {"onde": lista, "area": palavra(b, r + 0x18), "ponto": struct.unpack_from("<HH", b, r + 0x20), **criatura(b[cre:cre + tam])}


def no_sav(b):
    p = 8
    while p < len(b):
        n = struct.unpack_from("<I", b, p)[0]
        nome, p = palavra(b, p + 4, n), p + 4 + n
        tam = struct.unpack_from("<I", b, p + 4)[0]
        if nome.lower().endswith(".are"):
            d = zlib.decompress(b[p + 8:p + 8 + tam])
            at, quantos = struct.unpack_from("<I", d, 0x54)[0], struct.unpack_from("<H", d, 0x58)[0]
            for a in range(at, at + 272 * quantos, 272):
                cre, ct = struct.unpack_from("<II", d, a + 0x88)
                if ct >= 0x2D4:
                    yield {"onde": "area guardada", "area": nome[:-4], "ponto": struct.unpack_from("<HH", d, a + 0x20), **criatura(d[cre:cre + ct])}
        p += 8 + tam


def procura(pasta, nome):
    gam, sav = (next(x for x in Path(pasta).iterdir() if x.suffix.lower() == s).read_bytes() for s in (".gam", ".sav"))
    return [c for c in (*no_gam(gam), *no_sav(sav)) if c["nome"] == nome.lower()]


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("saves", nargs="+", type=Path)
    a.add_argument("--nome", default="imoen2")
    o = a.parse_args(argv)
    falta = 0
    for s in o.saves:
        achou = procura(s, o.nome)
        falta |= not achou
        print(f"== {s}: {len(achou)}")
        for c in achou:
            print(f"  {c['onde']}: {c['area'] or '(sem area)'} {c['ponto']} roteiro {c['roteiro']} conversa {c['conversa']} {c['proprias']}")
    return int(falta)


if __name__ == "__main__":
    sys.exit(main())
