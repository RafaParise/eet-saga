#!/usr/bin/env python3
"""provar_mapa_no_save.py - ligacao nova no mapa do mundo chega a um save gravado antes dela? numa COPIA (P284, volta pelo Luth; pc-linux, 27/12/2026)

O save leva o proprio WORLDMAP.WMP. Aqui o jogo ganha duas ligacoes que o save-base nao tem (id1000 com id2100, ida e volta), o save antigo e aberto e gravado de novo, e o mapa do save novo diz qual venceu.
Uso: python3 provar_mapa_no_save.py COPIA DESTINO [--so-comparar]      ~1 min; desfaz o mapa da copia no fim
Saida 0 = a ligacao nova CHEGA ao save antigo; 1 = NAO chega (a passagem tem de sair por porta ou roteiro); 2 = sem prova
"""
import argparse
import shutil
import struct
import sys
import zlib
from pathlib import Path

import provar_contrafeiticos as c

p, E = c.p, c.E
NOVAS = [("id1000", "id2100"), ("id2100", "id1000")]
LIG, AREA, MAPA = 216, 240, 184


def txt(b):
    return b.split(b"\0")[0].decode("latin1").lower()


def do_save(b):
    """o WORLDMAP.WMP de dentro de um .SAV"""
    o = 8
    while o < len(b):
        n, = struct.unpack_from("<I", b, o)
        tam, = struct.unpack_from("<I", b, o + 8 + n)
        if txt(b[o + 4:o + 4 + n]) == "worldmap.wmp":
            return zlib.decompress(b[o + 12 + n:o + 12 + n + tam])
        o += 12 + n + tam
    return None


def tabela(d):
    """(onde esta o cabecalho do 1o mapa, areas, inicio das areas, inicio das ligacoes, quantas)"""
    m, = struct.unpack_from("<I", d, 12)
    return (m, *struct.unpack_from("<IIII", d, m + 0x20))


def ligacoes(d):
    """{(de, lado, para)}"""
    _m, na, oa, ol, _nl = tabela(d)
    nome = [txt(d[oa + AREA * i:oa + AREA * i + 8]) for i in range(na)]
    out = set()
    for i in range(na):
        for q in range(4):
            a, n = struct.unpack_from("<II", d, oa + AREA * i + 0x50 + 8 * q)
            out |= {(nome[i], q, nome[struct.unpack_from("<I", d, ol + LIG * (a + j))[0]]) for j in range(n)}
    return out


def ligar(d, novas):
    """o mapa com uma ligacao a mais por par, no 1o lado vazio da area; a tabela inteira vai para o fim do arquivo"""
    d = bytearray(d)
    m, na, oa, ol, nl = tabela(d)
    nome = [txt(d[oa + AREA * i:oa + AREA * i + 8]) for i in range(na)]
    tab = bytearray(d[ol:ol + LIG * nl])
    for de, para in novas:
        i = nome.index(de)
        q = next(q for q in range(4) if not struct.unpack_from("<I", d, oa + AREA * i + 0x54 + 8 * q)[0])
        struct.pack_into("<II", d, oa + AREA * i + 0x50 + 8 * q, len(tab) // LIG, 1)
        x = bytearray(LIG)
        struct.pack_into("<I32sII", x, 0, nome.index(para), b"", 4, 1)
        tab += x
    struct.pack_into("<II", d, m + 0x28, len(d), len(tab) // LIG)
    return bytes(d + tab)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not o.so_comparar:
        shutil.rmtree(o.destino, ignore_errors=True)
        shutil.copytree(p.BASE, o.destino / "base")
        alvo = next(x for x in (o.copia / "override").iterdir() if x.name.lower() == "worldmap.wmp")
        antes = alvo.read_bytes()
        try:
            alvo.write_bytes(ligar(antes, NOVAS))
            fases = [(1500, "uvLog('comeca')"), (3000, E("SaveGame(1)")), (1500, "uvLog('salvo.')"), (400, "uvLog('fim')")]
            for y in p.rodar(o.copia, o.destino, {"mapa": fases}, {"mapa": "log:UVREF.salvo[.] saves:s0,0 foto:fim log:UVREF.fim"}, base=o.destino / "base", juntos=1)["mapa"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            alvo.write_bytes(antes)
    registro = o.destino / "base"
    if not registro.is_dir() or not any(x.suffix.lower() == ".sav" for x in registro.iterdir()):
        print(f"SEM PROVA: não há save .sav em {registro}")
        return 2
    velho = next(x for x in (o.destino / "base").iterdir() if x.suffix.lower() == ".sav")
    novos = [x for x in (o.destino / "mapa/s0").rglob("*") if x.suffix.lower() == ".sav" and "000000001-" in str(x)]
    pares = [set(NOVAS) & {(a, b) for a, _q, b in ligacoes(do_save(f.read_bytes()))} for f in (velho, *novos)]
    if len(pares) < 2 or pares[0]:
        print("SEM PROVA: falta o save novo, ou o antigo ja tinha as ligacoes")
        return 2
    chegou = pares[-1] == set(NOVAS)
    print("a ligacao nova", "CHEGA" if chegou else "NAO chega", "ao save antigo:", sorted(pares[-1]))
    return 0 if chegou else 1


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
