#!/usr/bin/env python3
"""provar_captura.py - o familiar na captura: de Siege of Dragonspear à masmorra do BG2 (AR0602), numa CÓPIA (P229, P236; univo-core, 26/12/2026)

Parte do save "pegou" da prova da passagem (BD0103, com as coisas de volta), três da equipe chamam o familiar, e a emboscada do fim (BD6100) leva todos.
A história tira os itens da equipe (isso é da provar_passagem.py); aqui só contam o familiar, a vida extra do dono e quem está na equipe.
Uso: python3 provar_captura.py COPIA DESTINO [--base SAVE] [--consertado] [--so-comparar]     ~3 min
--consertado: joga com o consertos_familiar_idade.tph posto só durante a prova; a vida extra passa de 6 a 12
Saída 0 = os três chegam na forma do BG2; 1 = algum sumiu ou mudou errado; 2 = sem prova
"""
import argparse
import sys
from pathlib import Path

import provar_trono as t

pp = t.pp
BASE = Path.home() / ".cache/eet-final/passagem/partida/pegou"


def fases():
    ev, salva = pp.r.eval_, pp.r.eval_("SaveGame(1)")
    chama = [(5000, ev(f'ActionOverride(Player{p},ReallyForceSpellRES("SPWI123",Player{p}))')) for p in (1, 2, 3)]
    return [(1000, ev('SetGlobal("TUTFAM01","GLOBAL",1)')), *chama, (7000, salva), (30000, "game:SelectAll() uvC:MoveToArea('BD6100')"),
            (70000, ev('SetGlobal("bd_finale","bd6100",5)')),
            # a Imoen solta a equipe e, com 7, o jogo abre a tela "quem sai?", que congela o mundo: a troca do familiar só roda depois dela
            (25000, ev('SetGlobal("UVIMO","GLOBAL",1)')), (2500, "uvSemImoen()"), (15000, "worldScreen:OnPickPartyDoneButtonClick()"),
            (7000, salva), (2000, "uvLog('fim')")]


def passos():
    return (pp.v.ABRE + "log:UVREF.faz.5[.] saves:dragonspear,1 log:UVREF.faz.6[.] espera:3 " + "pula:UVREF.faz.7[.] " * 2 + "espera:3 "
            + "pula:UVREF.faz.8[.] " * 3 + "espera:2 " + "log:UVREF.faz.11[.] " * 3 + "saves:masmorra,2 foto:masmorra").split()


def comparar(lidas, gente, consertado):
    ruim = [] if lidas[1]["area"] == "AR0602" else [f"a equipe está em {lidas[1]['area']}, esperava AR0602"]
    a, d = (t.bichos(x) for x in gente)
    if len(a) < 3:
        return ruim + [f"SEM PROVA: só {len(a)} familiar(es) antes da captura: {sorted(a)}"]
    ruim += [f"familiar {n} não chegou ao BG2: {d.get(n)}" for n in sorted(a) if d.get(n, ("",))[0] != "AR0602"]
    if list(lidas[0]["fichas"]) != list(lidas[1]["fichas"]):
        ruim.append(f"equipe {list(lidas[0]['fichas'])} -> {list(lidas[1]['fichas'])}")
    vidas = [x for q, f in lidas[0]["fichas"].items() if (y := lidas[1]["fichas"].get(q)) for x in pp.c.diferencas(f, y) if "vida max" in x]
    return ruim + t.vida_certa(vidas, 3 * consertado, 6)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=BASE)
    ap.add_argument("--consertado", action="store_true")
    ap.add_argument("--instalado", action="store_true", help="a cópia já tem o conserto: nada é posto, e a vida extra tem de subir")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar and t.jogar(a, pp.SEM_IMOEN + t.moldura(fases()), passos()):
        return 2
    lidas, gente = [], []
    for nome in ("dragonspear", "masmorra"):
        s = pp.v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        lidas.append(pp.ler(s))
        gente.append(t.fam.ler(s))
        print(f"{nome}: {lidas[-1]['area']}, {len(lidas[-1]['fichas'])} na equipe, familiares {t.bichos(gente[-1])}")
    ruim = comparar(lidas, gente, a.consertado or a.instalado)
    print(*ruim or ["os três familiares chegaram ao BG2 na idade nova, com os mesmos donos"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
