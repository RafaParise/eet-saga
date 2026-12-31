#!/usr/bin/env python3
"""biografias_do_save.py SAVE... - P384: a biografia de cada um da equipe, lida do save (so le).

A ficha guarda um numero (fala 74: 0xA4 + 4*74). De 0xF00000 para cima o texto e do usuario e mora no default.toh, dentro do BALDUR.SAV; abaixo, no dialog.tlk.
SAVE = a pasta do save, ou uma pasta com varios. Saida 0 = cada um com texto proprio; 1 = numero sem texto, texto vazio ou o mesmo texto do usuario (ou uma versao dele) em duas pessoas; 2 = nenhum save na pasta.
default.toh das Enhanced Editions: 'TLK ', versao 2, soma, quantos, 0x14; pares (numero, onde comeca); os textos em UTF-8, com zero no fim.
"""
import argparse
import difflib
import struct
import sys
import zlib
from pathlib import Path

BIO, DO_USUARIO = 0xA4 + 4 * 74, 0xF00000


def do_sav(d):
    """{arquivo: bytes} do BALDUR.SAV"""
    o, out = 8, {}
    while o < len(d) - 4:
        n, = struct.unpack_from("<I", d, o)
        nome = d[o + 4:o + 4 + n].split(b"\0")[0].decode("latin1").lower()
        _, c = struct.unpack_from("<II", d, o + 4 + n)
        o += 12 + n
        out[nome] = d[o:o + c]
        o += c
    return out


def textos(toh):
    """{numero: texto}"""
    if toh[:4] != b"TLK " or struct.unpack_from("<I", toh, 4)[0] != 2:
        raise ValueError("default.toh de outro formato")
    n, tab = struct.unpack_from("<II", toh, 0xC)
    pares = [struct.unpack_from("<II", toh, tab + 8 * k) for k in range(n)]
    base = tab + 8 * n - min((o for _, o in pares), default=0)  # o primeiro texto vem logo depois da tabela
    return {r: toh[base + o:].split(b"\0")[0].decode("utf-8", "replace") for r, o in pares}


def equipe(gam):
    o, n = struct.unpack_from("<II", gam, 0x20)
    out = []
    for k in range(o, o + 0x160 * n, 0x160):
        c, = struct.unpack_from("<I", gam, k + 4)
        out.append((gam[k + 0xC0:k + 0xE0].split(b"\0")[0].decode("utf-8", "replace"), struct.unpack_from("<i", gam, c + BIO)[0]))
    return out


def arquivo(pasta, nome):
    return next(p for p in pasta.iterdir() if p.name.lower() == nome).read_bytes()


def ler(pasta):
    """[(nome, numero, texto ou None)]; texto None = fala do jogo"""
    toh = do_sav(arquivo(pasta, "baldur.sav")).get("default.toh")
    t = textos(zlib.decompress(toh)) if toh else {}
    return [(nome, r, t.get(r, "") if r >= DO_USUARIO else None) for nome, r in equipe(arquivo(pasta, "baldur.gam"))]


def iguais(a, b):
    """a mesma, ou uma versao anterior dela: o texto que atropela e o do arquivo exportado, que pode ser de antes da ultima revisao (save dele de 22/07/2025)"""
    if a == b:
        return True
    m = difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False)
    return m.real_quick_ratio() > 0.9 and m.quick_ratio() > 0.9 and m.ratio() > 0.9


def erros(gente):
    out, dono = [], {}
    for nome, r, t in gente:
        if r == -1:
            out.append(f"{nome or '(recrutado)'}: sem biografia")
        elif t is not None and not t.strip():
            out.append(f"{nome}: o numero {r} nao tem texto no save")
        elif t is not None and (de := next((d for x, d in dono.items() if iguais(x, t)), None)):
            out.append(f"{nome}: a mesma biografia de {de}")
        elif t is not None:
            dono[t] = nome
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("saves", nargs="+", type=Path)
    ruins = lidos = 0
    for raiz in ap.parse_args(argv).saves:
        for g in sorted(p for p in raiz.rglob("*") if p.name.lower() == "baldur.gam"):
            gente = ler(g.parent)
            lidos += 1
            e = erros(gente)
            ruins += bool(e)
            print(f"{'ERRO ' if e else 'certo'} {g.parent.parent.name}/{g.parent.name}: " + "; ".join(f"{n or '-'}={r if t is None else repr(' '.join(t.split())[:28])}" for n, r, t in gente))
            print(*(f"      {x}" for x in e), sep="\n", end="\n" if e else "")
    print(f"{ruins} de {lidos} save(s) com biografia errada" if lidos else "nenhum save aqui: nada foi conferido")
    return int(bool(ruins)) if lidos else 2


if __name__ == "__main__":
    sys.exit(main())
