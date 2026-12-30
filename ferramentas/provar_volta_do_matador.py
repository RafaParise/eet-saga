#!/usr/bin/env python3
"""provar_volta_do_matador.py - P175, em partida: a variavel Slayer10 fica em 2 enquanto o heroi e o Matador e vai a 0 quando ele volta a forma humana.

Uso: provar_volta_do_matador.py COPIA DESTINO [--arquivos PASTA]     ~1 min; --arquivos poe os da pasta (spinhumr.spl, spinhumv.eff) so durante a prova
Saida 0 = certo; 1 = defeito; 2 = sem prova.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_invocados as pi  # noqa: E402

q, E = pi.q, pi.E


def fases():
    diz = lambda n: f"uvLog('vale {n} ' .. uvLe('SLAYER10') .. '.')"  # noqa: E731
    return [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (2500, E('SetGlobal("Slayer10","GLOBAL",2)') + " " + E("ApplySpell(Player1,SLAYER_CHANGE_TWO)")), (6000, "uvLog('virou.')"), (500, diz("matador")),
            (5000, E('ActionOverride(Player1,ReallyForceSpellRES("SPINHUMR",Player1))')),
            (3000, "uvLog('voltou.')"), (500, diz("humano")), (400, "uvLog('fim')")]


def julgar(linhas):
    v = {m[1]: int(m[2]) for x in linhas if (m := re.search(r"vale (\w+) (\d+)", x))}
    return [(None if n not in v else v[n] == quer, f"{n}: Slayer10 = {v.get(n)}, esperado {quer}") for n, quer in (("matador", 2), ("humano", 0))]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--arquivos", type=Path)
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    base = a.destino / "base"
    shutil.rmtree(a.destino, ignore_errors=True)
    shutil.copytree(q.p.BASE, base)
    gam = q.v.gam_de(base)
    gam.write_bytes(q.mm.forte(gam.read_bytes()))
    postos = {a.copia / "override" / x.name: x.read_bytes() for x in (a.arquivos.iterdir() if a.arquivos else ())}
    linhas = q.p.rodar(a.copia, a.destino, {"mat": fases()}, {"mat": "log:UVREF.virou[.] foto:matador log:UVREF.voltou[.] foto:humano log:UVREF.fim"}, base=base, juntos=1, postos=postos)["mat"]
    fim = julgar(linhas)
    for ok, texto in fim:
        print({True: "certo    ", False: "ERRADO   ", None: "SEM PROVA"}[ok], texto)
    return 2 if any(ok is None for ok, _ in fim) else int(any(not ok for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
