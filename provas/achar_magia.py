#!/usr/bin/env python3
"""achar_magia.py - P164, numa COPIA: qual magia muda um atributo sem deixar o efeito dele na ficha (pc-linux, 25/12/2026).

Codigo binario: a magia numero N vai para as pessoas cujos bits de N estao ligados; quem mostra atributo fora da conta escreve o numero da culpada. Uma partida (~1,5 min), ate 31 magias.
Uso: python3 achar_magia.py COPIA DESTINO MAGIA... [--so-comparar]     Saida 0 = ninguem fora da conta; 1 = achou (diz quais); 2 = falta prova.
"""
import argparse
import sys
from pathlib import Path

import provar_acumulo as ac

v, p, r = ac.v, ac.p, ac.r


def pessoas(ns):
    """{pessoa: [magias]} pelos bits do numero de cada magia, a partir de 1"""
    if len(ns) > 31:
        raise ValueError("ate 31 magias por partida")
    return {i: [n for k, n in enumerate(ns, 1) if k >> i & 1] for i in range(5)}


def culpadas(ns, fora):
    """as magias que explicam, sozinhas, exatamente as pessoas fora da conta"""
    k = sum(1 << i for i in fora)
    return [ns[k - 1]] if 0 < k <= len(ns) else []


def fases(lancar):
    out = [(800, "uvLog('comeca')"), (2500, ac.E("SaveGame(1)"))]
    out += [(400, ac.E(f'ActionOverride("{v.MARCA}{i}",ApplySpellRES("{m}",Myself))')) for m, i in lancar]
    return out + [(1500, "uvLog('lancadas')"), (3000, ac.E("SaveGame(1)")), *ac.ve("com"), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("magias", nargs="+")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.copia.resolve().name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not o.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(r.equipe_padrao()).read_bytes()) if z[1][0x273] == 2)
        lancar, arq = [], {}
        for i, ms in pessoas(o.magias).items():
            for j in range(0, len(ms), 8):
                n = f"uvah{len(arq):03}"
                arq[o.copia / "override" / f"{n}.spl"] = ac.de_prova(ms[j:j + 8])
                lancar.append((n, i))
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(ac.mm.forte(v.montar(gam.read_bytes(), [(reg, ac.mm.ficha(molde, 2, (ac.NIVEL, 0)))] * 5)))
        try:
            for f, b in arq.items():
                f.write_bytes(b)
            p.rodar(o.copia, o.destino, {"acha": fases(lancar)}, {"acha": ac.ROTEIRO["juntas"]}, base=base, juntos=1)
        finally:
            for f in arq:
                f.unlink(missing_ok=True)
    pasta = o.destino / "acha"
    ss, ts = ac.dos_saves(pasta), ac.telas((pasta / "jogo.log").read_text(errors="replace"))
    if len(ss) != 2 or len(ts) != 5:
        print(f"{len(ss)} saves de 2 e {len(ts)} fichas de 5")
        return 2
    ruim = 0
    for nome, (op, lugar) in ac.ATRIBUTO.items():
        fora = []
        for i in range(5):
            f = ss[1][1][f"{v.MARCA}{i}"]
            tela, quer = int(ts["com", i + 1][f"attr.{nome}.current"]), ac.soma(f, op, f[lugar])
            if tela != quer:
                fora.append(i)
                print(f"{nome}: pessoa {i}: tela {tela}, conta {quer}")
        if fora:
            ruim = 1
            print(f"{nome}: culpada sozinha: {culpadas(o.magias, fora) or 'nenhuma, sao duas ou mais'}")
    print("alguma fora da conta" if ruim else "todas as contas fecham")
    return ruim


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
