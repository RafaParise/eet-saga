#!/usr/bin/env python3
"""sonda_perseguicao.py - qual condicao cala o inimigo no conserto da perseguicao (item 6 do consertos_sem_versao.tph)? O lider a vista, um roteiro por vez, na COPIA (univo-core, 26/12/2026)

Uso: python3 sonda_perseguicao.py COPIA DESTINO [--so A,B]     ~1 min por variante; imprime quantos goblins sairam do lugar em cada uma
"""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path

import fixpack_vale as fv
import provar_cenas_presas as c
import provar_perseguicao as p

INV = r"  OR\(2\)\s+!StateCheck\(Player\d,STATE_INVISIBLE\)[^\n]*\s+!CheckStat\(Myself,0,SEEINVISIBLE\)[^\n]*\n"
SAN = r"  OR\(2\)\s+CheckStat\(Player\d,0,SANCTUARY\)[^\n]*\s+!CheckStat\(Myself,0,SEEINVISIBLE\)[^\n]*\n"
UM = r"^IF\n(?:(?!^END$).)*?MoveToObject\(Player[2-6]\).*?^END\n"


def variantes(velho, novo):
    sem = lambda t, *rs: [t := re.sub(r, "", t, flags=re.S | re.M) for r in rs][-1]
    return {"velho": velho, "novo": novo, "sem-santuario": sem(novo, SAN), "sem-invisivel": sem(novo, INV), "sem-nenhuma": sem(novo, INV, SAN), "so-o-primeiro": sem(novo, UM)}


def texto(copia, bcs=None):
    """o roteiro em texto: o da copia, ou o destes bytes"""
    if bcs is None:
        return fv.desmontar(copia, [p.ROTEIRO])[p.ROTEIRO]
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        t = Path(t)
        (t / "override").mkdir()
        (t / "lang").symlink_to(copia / "lang")
        (t / "data").symlink_to(copia / "data")
        (t / "chitin.key").symlink_to(copia / "chitin.key")
        for x in (copia / "override").iterdir():
            if x.suffix.lower() == ".ids":
                (t / "override" / x.name).symlink_to(x)
        (t / "override" / f"{p.ROTEIRO}.bcs").write_bytes(bcs)
        return fv.desmontar(t, [p.ROTEIRO])[p.ROTEIRO]


def montar(copia, baf):
    """bytes do .bcs deste texto"""
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        t = Path(t)
        for d in ("override", "lang/en_US", "out"):
            (t / d).mkdir(parents=True)
        (t / "chitin.key").symlink_to(copia / "chitin.key")
        (t / "data").symlink_to(copia / "data")
        (t / "lang/en_US/dialog.tlk").symlink_to(copia / "lang/en_US/dialog.tlk")
        for x in (copia / "override").iterdir():
            if x.suffix.lower() == ".ids":
                (t / "override" / x.name).symlink_to(x)
        (t / "x.baf").write_text(baf, encoding="utf-8")
        r = subprocess.run(["weidu", "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--skip-at-view", "--out", "out", "x.baf"], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        f = next((x for x in (t / "out").iterdir() if x.suffix.lower() == ".bcs"), None)
        assert f, r.stdout[-800:]
        return f.read_bytes()


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--so", default="")
    a = a.parse_args(argv)
    copia, arq = a.copia.resolve(), p.ROTEIRO + ".bcs"
    vs = variantes(texto(copia), texto(copia, c.consertados(copia, (arq,))[arq]))
    alvo = next((x for x in (copia / "override").iterdir() if x.name.lower() == arq), copia / "override" / arq)
    antes = alvo.read_bytes() if alvo.exists() else None
    try:
        for nome, t in vs.items():
            if a.so and nome not in a.so.split(","):
                continue
            alvo.write_bytes(montar(copia, t))
            c.p.rodar(copia, a.destino, {nome: p.fases("visivel")}, {nome: p.PASSOS}, juntos=1)
            x, y = p.lugares(a.destino / nome / "s1"), p.lugares(a.destino / nome / "s2")
            print(f"{nome}: {p.vieram(x, y) if x and y else 'sem save'} sairam do lugar; heroi {y and y[0]}; depois {y and sorted(y[1])}", flush=True)
    finally:
        alvo.write_bytes(antes) if antes is not None else alvo.unlink(missing_ok=True)


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
