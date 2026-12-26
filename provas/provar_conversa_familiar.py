#!/usr/bin/env python3
"""provar_conversa_familiar.py - no BG2, falar com o familiar abre a conversa e "entre na mochila" o guarda? numa CÓPIA (P34, pergunta do pc-linux; univo-core, 26/12/2026)

O pc-linux viu a conversa abrir no BG1 (BG1001) e não abrir no AR0406 em duas partidas, com Dialogue(). Aqui a segunda pessoa da equipe chama o familiar no BG2 (AR0700) e fala com ele
de dois jeitos: Dialogue() dado ao familiar e, se ainda estiver solto, StartDialogueNoSet() pela pessoa.
Uso: python3 provar_conversa_familiar.py COPIA DESTINO [--base SAVE_DO_BG2] [--so-comparar]     ~2 min
Saída 0 = foi para a mochila de quem falou; 1 = continuou solto ou sumiu; 2 = sem prova
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import provar_trono as t

pp = t.pp
ev = pp.r.eval_


def fases():
    fala = ev('ActionOverride("uvfam1",ClearActions(Myself))') + " " + ev('ActionOverride("uvfam1",JumpToObject(Player2))')
    return [(1000, ev('SetGlobal("TUTFAM01","GLOBAL",1)')), (7000, ev('ActionOverride(Player2,ReallyForceSpellRES("SPWI123",Player2))')), (6000, ev("SaveGame(1)")),
            (1500, fala), (9000, ev('ActionOverride("uvfam1",Dialogue(Player2))')), (6000, ev("SaveGame(1)")),
            (9000, ev('ActionOverride(Player2,StartDialogueNoSet("uvfam1"))')), (6000, ev("SaveGame(1)")), (2000, "uvLog('fim')")]


def passos():
    r = pp.v.ABRE
    for n, nome, q in ((4, "solto", 1), (7, "falou", 2), (9, "falou2", 3)):
        r += f"log:UVREF.faz.{n}[.] " * 2 + f"foto:{nome} saves:{nome},{q} "
    return r.split()


def ler(save):
    """(solto?, [casa da equipe que tem o item dele])"""
    g = pp.v.gam_de(save).read_bytes()
    solto, com = False, []
    for onde, desloc in ((True, 0x20), (False, 0x30)):
        o, n = struct.unpack_from("<II", g, desloc)
        for p in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, p + 4)
            c = g[co:co + ct]
            solto |= pp.c.txt(c[0x280:0x2A0]).lower() == "uvfam1"
            if onde and re.search(rb"uvf\d\d1\0", c, re.I):
                com.append(struct.unpack_from("<H", g, p + 2)[0])
    return solto, com


def comparar(s):
    if not s["solto"][0]:
        return ["SEM PROVA: o familiar não nasceu"]
    for nome in ("falou", "falou2"):
        if s[nome] == (False, [1]):
            return []
        if not s[nome][0]:
            return [f"{nome}: sumiu do chão e o item está com {s[nome][1]}"]
    return ["a conversa não o guardou: continua solto depois de Dialogue() e de StartDialogueNoSet()"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.consertado, s = False, {}
    if not a.so_comparar and t.jogar(a, t.moldura(fases()) + t.fam.FALA, passos()):
        return 2
    for nome in ("solto", "falou", "falou2"):
        save = pp.v.ultimo(a.destino / "partida" / nome)
        if not save:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        s[nome] = ler(save)
        print(nome, "solto" if s[nome][0] else "fora do chão", "item com", s[nome][1])
    log = (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace")
    print("respostas dadas:", re.findall(r"UVREF responde (.{0,60})", log) or "nenhuma")
    ruim = comparar(s)
    print(*ruim or ["a conversa abre no BG2 e o guarda na mochila de quem falou"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
