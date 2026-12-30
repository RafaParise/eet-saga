#!/usr/bin/env python3
"""sondar_item_ao_convidado.py - item dado ao 7o ou ao 8o tambem aparece no protagonista? Em partida, numa COPIA _prova-*; um item-marca por modo de dar. (parise-linux, 30/12/2026)

O Minsc vira convidado; a Dynaheir fica de fora e faz o papel do NPC que da o item; o dragao-fada do heroi (Encontrar Familiar) e o familiar de verdade, para comparar. O save diz quem ficou com cada marca.
Uso: ~/.cache/eet-vaga.sh python3 sondar_item_ao_convidado.py COPIA DESTINO [--sem-biblioteca | --biblioteca ARQ.so] [--so-comparar]      ~1 min
     --biblioteca: outra versao dela (a do convidados_item.patch), no lugar da da EET
     --sem-biblioteca: sem a convidados.so, para saber se a copia e dela ou do motor do jogo
Saida 0 = cada item ficou so com quem devia; 1 = ha copia, sobra ou falta; 2 = sem prova
"""
import argparse
import os
import sys
from pathlib import Path

M, N = '"MINSC"', '"DYNAHEIR"'
da = lambda quem, item, a: f'ActionOverride({quem},GiveItemCreate("{item}",{a},1,0,0))'  # noqa: E731
ANTES = {"HELM01": ("NPC da a quem ainda NAO e convidado", "MINSC", [da(N, "HELM01", M)])}
MODOS = {
    "HELM02": ("NPC da ao protagonista", "Player1", [da(N, "HELM02", "Player1")]),
    "BOOT01": ("NPC da ao convidado (GiveItemCreate)", "MINSC", [da(N, "BOOT01", M)]),
    "BOOT02": ("protagonista da ao convidado (GiveItemCreate)", "MINSC", [da("Player1", "BOOT02", M)]),
    "RING02": ("o convidado cria para si (GiveItemCreate Myself)", "MINSC", [da(M, "RING02", "Myself")]),
    "AMUL02": ("NPC passa um item que tinha (GiveItem)", "MINSC", [f'ActionOverride({N},CreateItem("AMUL02",1,0,0))', f'ActionOverride({N},GiveItem("AMUL02",{M}))']),
    "BELT02": ("o convidado cria para si (CreateItem)", "MINSC", [f'ActionOverride({M},CreateItem("BELT02",1,0,0))']),
}
# o dragao-fada que o heroi chama com Encontrar Familiar: familiar de verdade. O motor da a ele E ao protagonista, e o conserto do convidado nao pode mudar isso
G = '"FAMFAIR"'
BICHO = {
    "BOOT04": ("NPC da ao familiar de verdade (GiveItemCreate)", ("FAMFAIR", "Player1"), [da(N, "BOOT04", G)]),
    "RING05": ("NPC passa ao familiar um item que tinha (GiveItem)", ("FAMFAIR", "Player1"), [f'ActionOverride({N},CreateItem("RING05",1,0,0))', f'ActionOverride({N},GiveItem("RING05",{G}))']),
}
TODOS = ANTES | MODOS | BICHO
PASSOS = "log:UVREF.salvou[.] espera:2 foto:depois saves:depois,1 log:UVREF.fim"


def cena(E):
    vira = " ".join(E(f"ActionOverride({M},{a})") for a in ("SetNumTimesTalkedTo(1)", "MakeGlobalOverride()", "ChangeEnemyAlly(Myself,FAMILIAR)", "AddFamiliar()", *(f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT"))))
    cria = " ".join(E(f'ActionOverride(Player1,CreateCreature("{f}",[{x}.{y}],0))') for f, x, y in (("MINSC4", 1010, 730), ("DYNAHE4", 1050, 700)))
    chama = E('ActionOverride(Player1,ReallyForceSpellRES("SPWI123",Player1))')  # TUTFAM01 = 1 vem da conjuracao, que lancar por acao pula
    calada = " ".join(E(f"ActionOverride({N},{a})") for a in ("SetNumTimesTalkedTo(1)", *(f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT"))))
    return [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)')), (2500, cria), (1200, calada),
            (900, " ".join(E(f"ActionOverride({q},DestroyAllEquipment())") for q in (M, N))),
            *((1200, E(a)) for _, _, acoes in ANTES.values() for a in acoes), (1500, vira), (300, E('SetGlobal("TUTFAM01","GLOBAL",1)')), (6000, chama),
            *((1200, E(a)) for _, _, acoes in (MODOS | BICHO).values() for a in acoes), (2500, E("SaveGame(1)")), (4500, "uvLog('salvou.')"), (400, "uvLog('fim')")]


def julgar(s):
    """([linhas], saida) do save, como o provar_familiar.ler o da"""
    fora = {n.upper(): x for n, x in s["fora"].items()}
    if "MINSC" not in fora or fora["MINSC"]["ea"] != 3:
        return ["SEM PROVA: o Minsc nao esta como convidado no save"], 2
    if fora.get("FAMFAIR", {"ea": 0})["ea"] != 3:
        return ["SEM PROVA: o dragao-fada nao esta como familiar no save"], 2
    leva = {"Player1": s["equipe"]["Player1"]["itens"], "MINSC": fora["MINSC"]["itens"], "FAMFAIR": fora["FAMFAIR"]["itens"], "NPC": fora.get("DYNAHEIR", {"itens": []})["itens"]}
    onde = {i: {q: t.count(i) for q, t in leva.items() if i in t} for i in TODOS}
    if onde["HELM02"] != {"Player1": 1} or onde["BELT02"] != {"MINSC": 1}:
        return [f"SEM PROVA: os controles falharam: {onde}"], 2
    out, ruim = [], 0
    for i, (nome, quem, _) in TODOS.items():
        quem = (quem,) if isinstance(quem, str) else quem
        certo = onde[i] == dict.fromkeys(quem, 1)
        ruim += not certo
        out.append(f"{'certo    ' if certo else 'DIFERENTE'} {nome}: devia {' e '.join(quem)}; ficou {onde[i] or 'com ninguem'}")
    return out, int(bool(ruim))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--sem-biblioteca", action="store_true")
    g.add_argument("--biblioteca", type=lambda x: Path(x).resolve(strict=True))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d
    import convidados
    import provar_familiar as pf
    from sondar_arma_de_longe import partida
    if not a.so_comparar:
        if not convidados.serve(a.copia):
            print("SEM PROVA: a biblioteca dos convidados nao conhece o executavel desta copia")
            return 2
        a.destino.mkdir(parents=True, exist_ok=True)
        os.environ.pop("UVABRIU_SO", None)
        if not a.sem_biblioteca:
            os.environ["UVABRIU_SO"] = str(a.biblioteca or convidados.compilar())
        partida(d, a.copia, a.destino, "item", {}, cena(d.E), PASSOS)
    s = d.v.ultimo(a.destino / "item/depois")
    if not s:
        print("SEM PROVA: a partida nao gravou o save")
        return 2
    linhas, saida = julgar(pf.ler(s))
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
