#!/usr/bin/env python3
"""provar_foruns.py - P175, numa COPIA com o univo_eet 1460: o que os jogadores contaram nos foruns, visto EM JOGO (26/12/2026).

  barril, vigia, cozinha   as tres derrotas de Dragonspear (bd3000, bdboarb2, bdcook): a equipe morre e a tela de fim de jogo (WORLD_DEATH) tem de abrir. Sem o conserto ela nunca abre e o jogo fica preso
  portal                   a derrota da OH4230, no BG2: a mesma cena que recomecava sozinha
  licenca                  mau no BG1: a venda da licenca de magia (BribedCowled) continua aberta; quem ja tinha perdido a recupera; em Athkatla o bloco original segue fechando
Uso: python3 provar_foruns.py COPIA DESTINO [--casos A,B] [--juntos N]      5 partidas, 3 juntas, ~2 min. Num jogo SEM o 1460 tem de sair 1.
Saida 0 = como tem de ser; 1 = diferente; 2 = falta prova.
"""
import argparse
import sys
from pathlib import Path

import prova_rapida as p
import provar_reforma as r

E = r.eval_
DERROTAS = ("barril", "vigia", "cozinha", "portal")
LE = "uvLog('licenca ' .. uvLe('BribedCowled'))"


def fases():
    ini = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end")]
    return {
        "barril": ini + [(6000, E('SetGlobal("Chapter","GLOBAL",10)') + " " + E('SetGlobal("bd_battle","GLOBAL",3)') + " " + E('SetGlobal("SPRITE_IS_DEADbdkeg","GLOBAL",1)')), (3000, "uvLog('mata') uvC:MoveToArea('BD3000')")],
        # os dois roteiros moram num gatilho (BD2000) e num recipiente (BD5100): aqui quem os roda e o cutspy, que nao morre (um figurante comum morria nas proprias bolas de fogo, antes de encerrar a cena)
        "vigia": ini + [(6000, "uvC:MoveToArea('BD2000')"), (9000, "uvC:CreateCreature('cutspy') " + E('SetGlobal("bd_barrels_destroyed","BD2000",1)')),
                        (3000, "uvLog('mata') " + E('ActionOverride("cutspy",ChangeAIScript("bdboarb2",OVERRIDE))'))],
        "cozinha": ini + [(6000, "uvC:CreateCreature('cutspy')"), (3000, E('ActionOverride("cutspy",GiveItemCreate("bdbwoosh",Myself,1,0,0))')),
                          (3000, "uvLog('mata') " + E('ActionOverride("cutspy",ChangeAIScript("bdcook",OVERRIDE))'))],
        "portal": ini + [(6000, E('SetGlobal("Chapter","GLOBAL",14)') + " uvC:MoveToArea('OH4230')"), (9000, "uvLog('mata') " + E('SetGlobalTimer("OHR_TIMER_PORTAL","OH4230",1)'))],
        "licenca": ini + [(6000, E('SetGlobal("ENDOFBG1","GLOBAL",0)') + " " + E("ReputationSet(2)")), (8000, LE), (500, E('SetGlobal("BribedCowled","GLOBAL",2)')), (8000, LE),
                          (500, E('SetGlobal("ENDOFBG1","GLOBAL",2)')), (8000, LE), (500, "uvLog('fim')")],
    }


def julgar(linhas):
    """linhas = {caso: [linha UVREF]}; devolve [(ok ou None, frase)]"""
    js = []
    for caso, x in linhas.items():
        if caso in DERROTAS:
            js.append((None if "mata" not in x else "tela de morte" in x, f"{caso}: a equipe morre e a tela de fim de jogo abre"))
            continue
        v = [int(z.split()[1]) for z in x if z.startswith("licenca ")]
        # as linhas repetidas saem uma vez so (prova_rapida): certo = 0, 0, 2; com o defeito = 2, 2, 2
        js.append((None if "fim" not in x or not v else v == [0, 2], f"licenca: aberta no BG1, recuperada, e fechada so em Athkatla (lido: {v})"))
    return js


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="barril,vigia,cozinha,portal,licenca")
    ap.add_argument("--juntos", type=int, default=3)
    o = ap.parse_args(argv)
    casos = {k: x for k, x in fases().items() if k in o.casos.split(",")}
    passos = {k: "log:UVREF.fim foto:fim" if k == "licenca" else "log:UVREF.mata " * 3 + "log:UVREF.tela.de.morte " * 3 + "espera:1 foto:fim" for k in casos}
    linhas = p.rodar(o.copia.resolve(), o.destino, casos, passos, ganchos={**p.CAPITULO, "name 'WORLD_DEATH'": "uvMorte()"}, juntos=o.juntos,
                     extra="function uvMorte() if not uvMorreu then uvMorreu = true uvLog('tela de morte') end return '' end\n")
    for k, x in linhas.items():
        print(f"== {k}", *(z for z in x if not z.startswith("fase")), sep="\n   ")
    js = julgar(linhas)
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
