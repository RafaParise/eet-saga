#!/usr/bin/env python3
"""provar_bau_sod.py - o que se guarda no bau do acampamento do SoD chega ao BG2? numa COPIA, sem e com o bau_do_sod.tph (P234; pc-linux, 26/12/2026)

A partida guarda dois itens no bau do acampamento (BD3000), vai a saida da masmorra (AR0700) no ponto em que a cena acabou (CutScene01 = 5) e grava. A viagem do meio (captura e masmorra) nao e jogada.
Uso: ~/.cache/eet-vaga.sh python3 provar_bau_sod.py COPIA DESTINO [--original JOGO] [--so-comparar]      2 partidas de ~1,5 min. OLHAR AS FOTOS.
Saida 0 = sem o conserto somem, com ele estao nos escombros; 1 = nao; 2 = falta prova.
"""
import argparse
import sys
from pathlib import Path

import provar_casas as c
import provar_escolha
import provar_liia
import provar_resistencias
import provar_saidas as q
import roteiro_consertado

p, E, V = q.p, q.E, c.VAR
ITENS, CASOS = ("misc42", "misc43"), ("bau-antes", "bau-depois")


def fases():
    return [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (1500, c.ANTES["bases"]["bd3000"]), (12000, "game:SelectAll() uvC:MoveToArea('BD3000')"),
            (2500, " ".join(E(f'ActionOverride("PlayerChest00",CreateItem("{i}",1,0,0))') for i in ITENS)), (3000, "game:CenterOnGroupLeader() uvLog('acampou.')"),
            (1500, V("Chapter", 14) + " " + V("UVDEVOLVE", 0)), (12000, "game:SelectAll() uvC:MoveToArea('AR0700')"), (5000, V("CutScene01", 5, "AR0700")),  # variavel de area so pega com a area carregada (26/12)
            (3000, E("ActionOverride(Player1,JumpToPoint([2740.930]))")), (3000, "game:SelectAll() game:CenterOnGroupLeader()"), (4000, E("SaveGame(1)")), (500, "uvLog('saiu.')"), (6000, "uvLog('fim')")]


PASSOS = "log:UVREF.acampou[.] foto:acampou log:UVREF.saiu[.] foto:saiu saves:fim,0 log:UVREF.fim"


def ler(pasta):
    """(quantos dos itens no acampamento, quantos nos escombros); None = falta o save ou uma das areas, ou a devolucao da masmorra nem rodou"""
    g = max((x for x in pasta.rglob("*") if x.name.lower() == "baldur.sav"), key=lambda x: x.stat().st_mtime, default=None)
    if g and not provar_escolha.globais(next(x for x in g.parent.iterdir() if x.name.lower() == "baldur.gam").read_bytes()).get("UVDEVOLVE"):
        return None
    a = provar_liia.areas(g.read_bytes()) if g else {}
    if not {"bd3000.are", "ar0700.are"} <= set(a):
        return None
    return tuple(len(set(ITENS) & set(c.no_bau(a[n], b))) for n, b in (("bd3000.are", "PlayerChest00"), ("ar0700.are", "UVESCOMB")))


def julgar(r):
    """saida; r = {caso: ler()}"""
    if any(r.get(x) is None for x in CASOS):
        return 2
    return int(not (r["bau-antes"] == (2, 0) and r["bau-depois"] == (0, 2)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--original", type=Path, default=Path.home() / "Jogos/_prova-helm", help="jogo sem o conserto, so lido")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    copia = o.copia.resolve()
    if not copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not o.so_comparar:
        sem = provar_resistencias.mm.gm.Leitor(o.original).ler("ar0700", "bcs")
        com = roteiro_consertado.consertar(o.original, Path(__file__).with_name("bau_do_sod.tph"), ["ar0700"], juntos=["bd3000.bcs"])["ar0700"][0]
        f = q.achar(copia / "override", "ar0700.bcs")
        antes = f.read_bytes()
        try:
            for x in CASOS:
                f.write_bytes(com if x == "bau-depois" else sem)
                for z in p.rodar(copia, o.destino, {x: fases()}, {x: PASSOS}, base={x: p.BASE}, juntos=1, extra=q.TELA).values():
                    print(f"== {x}", *(y[:200] for y in z if y.startswith(("ERRO", "nao"))), sep="\n   ")
        finally:
            f.write_bytes(antes)
    r = {x: ler(o.destino / x / "fim") for x in CASOS}
    for x in CASOS:
        print(x, "falta o save" if r[x] is None else "no acampamento {}, nos escombros {}".format(*r[x]))
    s = julgar(r)
    print({0: "certo", 1: "ERRADO", 2: "SEM PROVA"}[s])
    return s


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
