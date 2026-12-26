#!/usr/bin/env python3
"""provar_perseguicao.py - P178, numa COPIA: no Icewind Dale 1 o inimigo alertado ia ate o 1o da equipe no mapa inteiro, mesmo invisivel (univo-core, 26/12/2026)

A equipe entra no Vale de Kuldahar (ID2000), o grupo de goblins e posto em alerta e a prova grava duas vezes, com 20 s no meio. Conta quantos goblins do roteiro GNTEAM1M sairam do lugar.
  invisivel-velho / invisivel-novo   o 1o da equipe invisivel: com o roteiro velho vem; com o consertado ficam
  visivel-novo                       sem invisibilidade: o consertado ainda persegue
Uso: python3 provar_perseguicao.py COPIA DESTINO [--so-comparar]     3 partidas, ~1,5 min cada
Saida 0 = certo; 1 = errado; 2 = falta prova.
"""
import argparse
import math
import struct
import sys
from pathlib import Path

import provar_cenas_presas as c
import provar_risco as risco

AREA, ROTEIRO, MAIOR = "ID2000", "gnteam1m", 60
CASOS = {"invisivel-velho": True, "invisivel-novo": False, "visivel-novo": True}  # caso: os goblins tem de vir?


def fases(caso):
    some = c.E('ActionOverride(Player1,ReallyForceSpellRES("SPWI206",Myself))') if caso.startswith("invisivel") else "uvLog('a vista')"
    return [(1500, "if not uvC then uvC = C or CLUAConsole:new() end uvLog('comeca')"), (500, some), (9000, f"uvC:MoveToArea('{AREA}')"), (300, some + " uvLog('chegou')"),
            (2500, "game:SelectAll() game:CenterOnGroupLeader() " + c.E("SaveGame(1)")), (500, "uvLog('salvo1.')"), (20000, c.E(f'SetGlobal("MAP_GROUP_HOSTILE1","{AREA}",1)')), (2500, c.E("SaveGame(1)")), (500, "uvLog('salvo2.')"), (500, "uvLog('fim')")]


PASSOS = "log:UVREF.chegou foto:chegou log:UVREF.salvo1[.] saves:s1,1 log:UVREF.salvo2[.] saves:s2,1 foto:fim log:UVREF.fim"


def lugares(pasta):
    """(onde esta o 1o da equipe, [posicao] dos goblins do roteiro)"""
    s = max((x for x in Path(pasta).glob("000000001*") if (x / "BALDUR.gam").is_file()), key=lambda x: (x / "BALDUR.gam").stat().st_mtime, default=None)
    if not s:
        return None
    g = (s / "BALDUR.gam").read_bytes()
    o, = struct.unpack_from("<I", g, 0x20)
    eu = struct.unpack_from("<HH", g, o + 0x20)
    sav = next(z for z in s.iterdir() if z.name.lower() == "baldur.sav").read_bytes()
    are = next((a for n, a in risco.pi.area(sav).items() if n.upper() == AREA + ".ARE"), None)
    if are is None:
        return None
    o, n = struct.unpack_from("<IH", are, 0x54)
    out = []
    for z in range(o, o + 0x110 * n, 0x110):
        cre, = struct.unpack_from("<I", are, z + 0x88)
        ks = [are[q:q + 8].split(b"\0")[0].decode("latin1").lower() for q in (*(z + k for k in (0x50, 0x58, 0x60, 0x68, 0x70, 0x78)), *((cre + k for k in (0x248, 0x250, 0x258, 0x260, 0x268)) if cre else ()))]
        if ROTEIRO in ks:
            out.append(struct.unpack_from("<HH", are, z + 0x20))
    return eu, out


def vieram(antes, depois):
    """(quantos sairam do lugar, quantos sao). O save muda a ordem das criaturas: quem saiu e a posicao que nao esta perto de nenhuma de antes"""
    return sum(all(math.dist(a, b) >= MAIOR for a in antes[1]) for b in depois[1]), len(depois[1])


def julgar(m):
    for caso, vem in CASOS.items():
        v = m.get(caso)
        if not v or v[1] < 4:
            yield None, f"{caso}: {v}, goblins de menos ou sem save"
        else:
            yield (v[0] >= 3 if vem else v[0] == 0), f"{caso}: {v[0]} de {v[1]} goblins sairam do lugar"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    copia = a.copia.resolve()
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if not a.so_comparar:
        arq = ROTEIRO + ".bcs"
        novo = c.consertados(copia, (arq,))[arq]
        alvo = next((x for x in (copia / "override").iterdir() if x.name.lower() == arq), copia / "override" / arq)
        velho = alvo.read_bytes() if alvo.exists() else None
        try:
            for caso in CASOS:
                if caso.endswith("novo"):
                    alvo.write_bytes(novo)
                print(f"{caso}:", *c.p.rodar(copia, a.destino, {caso: fases(caso)}, {caso: PASSOS}, juntos=1)[caso], sep="\n   ", flush=True)
        finally:
            alvo.write_bytes(velho) if velho is not None else alvo.unlink(missing_ok=True)
    m = {}
    for caso in CASOS:
        x, y = lugares(a.destino / caso / "s1"), lugares(a.destino / caso / "s2")
        if x and y:
            print(f"   {caso}: equipe em {x[0]}; antes {sorted(x[1])[:5]}; depois {sorted(y[1])[:5]}")
            m[caso] = vieram(x, y)
    js = list(julgar(m))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRADO'} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
