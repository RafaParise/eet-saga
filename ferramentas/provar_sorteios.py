#!/usr/bin/env python3
"""provar_sorteios.py - P196, numa COPIA: o que o motor poe no bau quando o sorteio cai em item vazio (00EMPTY) ou que nao existe?

A tabela de sorteio da copia e trocada durante a partida: RT01_L so da 00EMPTY, RT02_L so da item inexistente (UVNADA), RT01_M so da AROW11 (controle).
O heroi visita iw2001 e iw2002, grava, e o programa le os baus no save. A tabela volta como estava.
Uso: python3 provar_sorteios.py COPIA DESTINO [--so-comparar] [--normal]   (~3 min). --normal: nao troca a tabela (prova do conserto). Em 25/12/2026: os dois viram vaga nula (nome em branco), nada chega a mochila; o inexistente e tesouro perdido. Saida 0 = nenhum item vazio nem inexistente em bau; 1 = ha; 2 = sem prova
"""
import argparse
import re
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_gatilhos_iwd as g  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

p, pe, E = g.p, g.pe, g.E
AREAS = {"iw2001": (564, 1900), "iw2002": (982, 2080), "iw2000": (1212, 2600), "iw2100": (1900, 1268)}
FIXO = {"RT01_L": "00EMPTY", "RT02_L": "UVNADA", "RT01_M": "AROW11"}


def fases():
    vai = lambda a, x, y: [(9000, f"uvA('SetGlobal(\"UVP196\",\"GLOBAL\",1)') uvC:MoveToArea('{a.upper()}')"), (2000, E(f"ActionOverride(Player1,JumpToPoint([{x}.{y}]))"))]  # noqa: E731
    out = vai("iw2001", *AREAS["iw2001"])[:1] + g.IMORTAL
    for a, (x, y) in AREAS.items():
        out += vai(a, x, y)
    out += [(4000, E(f'SetGlobal("{pe.MARCA}","GLOBAL",1)') + " " + E("SaveGame(1)")), (3000, "uvLog('um')")]
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]


def baus(save):
    """{area: itens} das areas gravadas"""
    f = next(x for x in Path(save).iterdir() if x.name.lower() == "baldur.sav")
    b, q, out = f.read_bytes(), 8, {}
    while q + 4 <= len(b):
        n, = struct.unpack_from("<I", b, q)
        nome = res(b[q + 4:q + 4 + n])
        q += 4 + n
        _, c = struct.unpack_from("<II", b, q)
        if nome.endswith(".are"):
            d = zlib.decompress(b[q + 8:q + 8 + c])
            k, o = struct.unpack_from("<H", d, 0x76)[0], struct.unpack_from("<I", d, 0x78)[0]
            out[nome[:-4]] = [res(d[o + 20 * i:o + 20 * i + 8]) for i in range(k)]
        q += 8 + c
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--so-comparar", action="store_true")
    a.add_argument("--normal", action="store_true")
    a = a.parse_args(argv)
    if not a.copia.resolve().name.startswith("_prova"):
        sys.exit("so roda numa copia chamada _prova-*")
    l = Leitor(a.copia)
    tab = l.over["rndtres.2da"]  # na copia ele se chama RNDTRES.2DA
    antes = lembra(tab)
    if not a.so_comparar:
        try:
            if not a.normal:
                t = antes.decode("latin-1")
                for k, v in FIXO.items():
                    t, n = re.subn(rf"(?mi)^{k}(\s.*)$", lambda m, k=k, v=v: k + " " + " ".join([v] * len(m[1].split())), t)
                    assert n == 1, k
                tab.write_bytes(t.encode("latin-1"))
            r = p.rodar(a.copia, a.destino, {"sorteio": fases()}, {"sorteio": "log:UVREF.um " * 5 + "saves:s1,1 foto:um log:UVREF.fim"}, base=g.can.BASE, ganchos={**pe.GANCHOS, **p.CAPITULO}, juntos=1, extra=pe.AJUDA + g.ULTIMA)
            print(*(x for x in r["sorteio"] if x.startswith("ERRO")), sep="\n")
        finally:
            devolve(tab, antes)
    save = pe.do_bloco(a.destino / "sorteio/s1", 1)
    if save is None:
        print("SEM PROVA: a partida nao gravou")
        return 2
    itm, ruim, vistas = set(l.nomes("itm")), 0, baus(save)
    for area in sorted(set(AREAS) & set(vistas)):
        o = struct.unpack_from("<I", l.ler(area, "are"), 0x78)[0]
        d = l.ler(area, "are")
        orig = [res(d[o + 20 * i:o + 20 * i + 8]) for i in range(struct.unpack_from("<H", d, 0x76)[0])]
        sujos = [x for x in vistas[area] if x == "00empty" or x and x not in itm]
        ruim += len(sujos)
        print(f"{area}: {len(orig)} itens na area original, {len(vistas[area])} gravados; vazios ou inexistentes: {sujos}; marcadores que ficaram: {[x for x in vistas[area] if re.match('rt|ramo|z0rg', x)]}; vagas nulas: {vistas[area].count(chr(0)[:0])}; novos: {[x for x in vistas[area] if x not in orig][:12]}")
    print(f"{ruim} item(ns) vazio(s) ou inexistente(s) em bau")
    return int(bool(ruim)) if vistas else 2


if __name__ == "__main__":
    sys.exit(main())
