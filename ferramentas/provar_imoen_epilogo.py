#!/usr/bin/env python3
"""provar_imoen_epilogo.py - P50 e P82, numa COPIA: no epilogo do Siege (BD6200) a Imoen aparece e a historia anda? (01/01/2027)

O EET troca a Imoen criada na hora por MoveGlobal("BD6200","imoen2"), que so acha quem ainda esta na lista do save. O EndlessBG1 (c#st2so2, fim do BG1) leva a
Imoen verdadeira ao BG0110, guarda as coisas dela no bau e manda DestroySelf. Se ela sai da lista ali e nada a repoe, o epilogo para em BD_PLOT 660.
A chegada e a do jogo: a porta do BD6000 deixa a equipe em [1048.616]. O roteiro da area dispara assim que ela carrega e a Imoen chama a conversa UMA vez; nas duas primeiras partidas
(01/01) o heroi chegava longe e so depois saltava para perto: a conversa se perdia ate no controle, por culpa da prova.
  direto   controle: o save vai ao epilogo sem passar pelo fim do BG1 (a Imoen segue na lista)
  fora     fim do BG1 com ela fora da equipe, depois o epilogo
  membro   fim do BG1 com ela na equipe, depois o epilogo
Uso: python3 ferramentas/provar_imoen_epilogo.py COPIA DESTINO [--so CASO ...]      (~2,5 min por caso, uma partida por vez; pela eet-vaga.sh)
Saida 0 = em todos ela veio e falou (BD_PLOT passou de 660); 1 = em algum a historia parou; 2 = algum caso nao chegou ao epilogo, ou o controle falhou: nao prova nada.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_gatilhos_iwd as i  # noqa: E402

E = i.E
CASOS = ("direto", "fora", "membro")
VOLTAS = 14
CHEGA = 'ActionOverride(Player1,LeaveAreaLUA("BD6200","",[1048.616],2))'


def poe(**k):
    return " ".join(E(f'SetGlobal("{a}","GLOBAL",{b})') for a, b in k.items())


def vai(area, x, y, ms=12000):
    return [(ms, f"uvC:MoveToArea('{area}')"), (2500, E(f"ActionOverride(Player1,JumpToPoint([{x}.{y}]))"))]


def fases(caso):
    out = [(300, "uvSempreUltima = true " + poe(SPRITE_IS_DEADSAREVOK=1))]
    if caso != "direto":
        out += [(300, poe(CHAPTER=7, ENDOFBG1=0))] + vai("BG0108", 700, 480)
        if caso == "membro":  # a mesma entrada do caso sarevok-imoen do provar_gatilhos_iwd
            out += [(200, E('MoveGlobal("BG0108","imoen2",[720.520])')), (1500, E('ActionOverride("imoen2",SetNumTimesTalkedTo(1))')), (2500, E('ActionOverride("imoen2",JoinParty())'))]
        out += [(60000, "uvLog('fim do BG1') " + E("StartCutSceneMode()") + " " + E('StartCutSceneEx("c#st2so2",TRUE)')),
                (20000, E("EndCutSceneMode()")), (500, "uvLog('chegou com plot ' .. uvLe('BD_PLOT'))")]  # o 51 so vem depois da tela de capitulo (01/01: lido cedo, dava 0)
    out += [(4000, E(f'SetGlobal("{i.pe.MARCA}","GLOBAL",1)') + " " + E("SaveGame(1)")), (300, poe(CHAPTER=13, BD_PLOT=650)), (12000, E(CHEGA))]
    for n in range(VOLTAS):
        out.append((4000, E('ActionOverride("imoen2",SetGlobal("UVIMOEN","GLOBAL",1))') + f" uvLog('epilogo {n} plot ' .. uvLe('BD_PLOT') .. ' imoen ' .. uvLe('UVIMOEN'))"))
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]


def julga(caso, linhas):
    """('andou' | 'parou' | 'sem prova', o que se viu)"""
    vistos = [tuple(map(int, m.groups())) for x in linhas if (m := re.match(r"epilogo \d+ plot (-?\d+) imoen (\d+)", x))]
    if caso != "direto" and not any(x == "chegou com plot 51" for x in linhas):
        return "sem prova", "a cena do fim do BG1 nao levou ao Siege"
    if not vistos or max(a for a, _ in vistos) < 660:
        return "sem prova", f"o epilogo nao comecou: {vistos}"
    topo = max(a for a, _ in vistos)  # Imoen ausente = nenhuma ordem chegou a ela; a foto diz se ela esta la sem obedecer
    return ("andou" if topo > 660 else "parou"), f"BD_PLOT {topo}, Imoen {'na area' if any(b for _, b in vistos) else 'ausente'}"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--so", nargs="+", choices=CASOS, default=list(CASOS))
    o = a.parse_args(argv)
    passos = "log:UVREF.epilogo.1 " + "log:UVREF.epilogo.1 " * 6 + f"foto:chegada log:UVREF.epilogo.11 foto:depois {p.FIM} {p.FIM} saves:s1,1 foto:fim"
    saiu = p.rodar(o.copia, o.destino, {c: fases(c) for c in o.so}, {c: passos for c in o.so}, base=i.can.BASE if hasattr(i, "can") else p.BASE,
                   ganchos={**i.pe.GANCHOS, **p.CAPITULO}, juntos=1, extra=i.pe.AJUDA + i.ULTIMA)
    viu = {c: julga(c, z) for c, z in saiu.items()}
    for c, (q, por) in viu.items():
        print(f"{c}: {q} ({por})", *(x for x in saiu[c] if x.startswith("ERRO")), sep="\n  ")
    if any(q == "sem prova" for q, _ in viu.values()) or viu.get("direto", ("andou",))[0] != "andou":
        return 2
    return int(any(q == "parou" for q, _ in viu.values()))


if __name__ == "__main__":
    sys.exit(main())
