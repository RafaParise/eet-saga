#!/usr/bin/env python3
"""provar_aerie_recusada.py - P35 e P151, numa COPIA: a Aerie recusada no circo, com o Kalah vivo, volta depois? (01/01/2027)

Na AR0604 a resposta "Estou indo embora" (AERIE 3.3 e 50.2, fala 6) faz AerieTransform = 2 e EscapeArea(), e o componente 1010 a deixou de fora ate se ver em jogo.
Por leitura, morto o Kalah, o roteiro da AR0607 (o circo de volta ao normal) chama por ela com MoveGlobal: falta ver se ele acha quem saiu por EscapeArea.
  fica     controle: ela espera no lugar (fala 5)
  recusa   ela vai embora pela fala 6
Uso: python3 ferramentas/provar_aerie_recusada.py COPIA DESTINO      (~2 min por caso; pela eet-vaga.sh)
Saida 0 = recusada, ela esta no circo depois do Kalah; 1 = sumiu; 2 = o controle falhou ou ela nao chegou a sair: nao prova nada.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_boo as boo  # noqa: E402

E, eu = boo.E, boo.eu
CASOS = ("fica", "recusa")


def fases(caso):
    grava = E("SaveGame(1)")
    vai = ['SetGlobal("AerieTransform","GLOBAL",2)'] + (["EscapeArea()"] if caso == "recusa" else [])
    return [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"),
            (9000, E('SetGlobal("Chapter","GLOBAL",14)') + " uvC:MoveToArea('AR0604')"),
            (4000, eu("Aerie", 'SetGlobal("UVAERIE","GLOBAL",1)')),
            (30000, eu("Aerie", *vai)),
            (4000, eu("Aerie", 'SetGlobal("UVAERIE","GLOBAL",2)')),  # so quem ainda esta na area obedece
            (4000, grava), (500, "uvLog('meio')"),
            (12000, E('SetGlobal("SPRITE_IS_DEADKALAH","GLOBAL",1)') + " uvC:MoveToArea('AR0607')"),
            (4000, E("ActionOverride(Player1,JumpToPoint([360.420]))") + " " + eu("Aerie", 'SetGlobal("UVAERIE","GLOBAL",3)')),
            (4000, grava), (500, "uvLog('coroa')"), (3000, "uvLog('fim')")]


def julga(vistos):
    """{caso: (obedeceu na AR0604, obedeceu no circo, area no fim)} -> (saida, o que dizer)"""
    f, r = vistos.get("fica"), vistos.get("recusa")
    if not f or not r:
        return 2, "falta save"
    if f != (2, 3, "AR0607"):
        return 2, f"o controle nao chegou ao circo: {f}"
    if r[0] != 1:
        return 2, f"ela nao saiu da AR0604 pela recusa: {r}"
    return (0, "recusada, ela volta ao circo depois do Kalah") if r[1:] == (3, "AR0607") else (1, f"recusada, ela some: {r}")


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    o = a.parse_args(argv)
    passos = "espera:20 log:UVREF.meio saves:meio,0 log:UVREF.coroa foto:circo saves:coroa,0 log:UVREF.fim"
    o.destino.mkdir(parents=True, exist_ok=True)
    p.rodar(o.copia.resolve(), o.destino, {c: fases(c) for c in CASOS}, dict.fromkeys(CASOS, passos), base=boo.base_bg2(o.destino / "000000007-Base"), juntos=1)
    vistos = {}
    for c in CASOS:
        m, f = boo.ler(o.destino, c, "meio"), boo.ler(o.destino, c, "coroa")
        if m and f:
            vistos[c] = (m["var"].get("uvaerie", 0), f["var"].get("uvaerie", 0), f["Aerie"][1] if f["Aerie"] else "")
            print(f"{c}: depois da conversa em {m['Aerie'][1] if m['Aerie'] else 'lugar nenhum'!r}; no fim {vistos[c]}")
    k, diz = julga(vistos)
    print(diz)
    return k


if __name__ == "__main__":
    sys.exit(main())
