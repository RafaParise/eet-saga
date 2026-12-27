#!/usr/bin/env python3
"""provar_bosque.py - Fell Woods (Icewind Dale 2): mortas as árvores negras, a saída do bosque abre sem perícia nenhuma? numa CÓPIA (P177; pc-linux, 26/12/2026)

O relato público: sem a perícia de achar o caminho, a equipe não sai do bosque. No arquivo, a saída do IW5015 para o IW5004 abre quando as oito árvores negras morrem.
Aqui o herói clica na saída com as árvores vivas (controle: não pode sair), as oito morrem, a cena do próprio jogo roda (50cDTDed) e ele clica de novo: tem de chegar ao IW5004.
As árvores morrem por ordem, e o herói não morre (anel): mede-se a passagem, não a luta.
Uso: ~/.cache/eet-vaga.sh python3 provar_bosque.py COPIA DESTINO [--so-comparar]      ~3 min. Saída 0 = certo; 1 = defeito; 2 = sem prova. Olhar as fotos.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import provar_familiar as fam  # noqa: E402
import provar_gatilhos_iwd as g  # noqa: E402

E = g.E
ARVORES = ("02_50TREDE_01", "02_50TREDG_03", "02_50TREDG_04", "02_50TREDG_05", "02_50TREDA_07", "02_50TREDA_08", "02_50TREDA_09", "02_50TREDA_10")
BOSQUE, FORA, MARCA = "IW5015", "IW5004", "ar5003_dark_tree_clear"
CLIQUE = "clique:556,235 espera:9 clique:556,235 espera:9 "  # o meio da saída To5004 (594,252 no mapa), com a vista no canto de cima


def fases():
    salva = lambda n: E(f'SetGlobal("{g.pe.MARCA}","GLOBAL",{n})') + " " + E("SaveGame(1)")  # noqa: E731
    vista = E("MoveViewPoint([640.360],INSTANT)")
    # o anel antes da viagem: chegando sem ele, os trolls da neve mataram o herói (26/12, 21h27). E sem os trolls: com 50SUOMA_HELP em 5 o roteiro da área os tira
    out = [*g.IMORTAL, (300, E('SetGlobal("50SUOMA_HELP","GLOBAL",5)')), (12000, f"uvA('SetGlobal(\"UVP169\",\"GLOBAL\",1)') uvC:MoveToArea('{BOSQUE}')"), (2500, E("ActionOverride(Player1,JumpToPoint([600.520]))")),
           (33000, vista + " uvLog('cena')"), (4000, salva(1)), (300, "uvLog('um')")]  # a espera conta DEPOIS de cada passo: é nela que os cliques acontecem
    out += [(400, E(f'Kill("{q}")')) for q in ARVORES]
    out += [(25000, "uvLog('mortas')"), (1500, vista), (33000, "uvLog('clica')"), (4000, salva(2)), (300, "uvLog('dois')")]
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]


def passos():
    return ("log:UVREF.cena " * 2 + "foto:antes " + CLIQUE + "log:UVREF.um " * 2 + "saves:s1,1 foto:um " + "log:UVREF.mortas " * 2 + "foto:mortas log:UVREF.clica espera:1 " + CLIQUE
            + "log:UVREF.dois " * 2 + "saves:s2,1 foto:dois log:UVREF.fim")


def julgar(antes, depois):
    """[defeitos]; antes e depois = (área, valor da marca das árvores)"""
    if antes[0] != BOSQUE or antes[1]:
        return [f"SEM PROVA: com as árvores vivas a equipe devia estar presa em {BOSQUE}, está em {antes}"]
    if not depois[1]:
        return ["SEM PROVA: as árvores morreram e o jogo não contou"]
    return [] if depois[0] == FORA else [f"árvores mortas e a saída não leva a {FORA}: a equipe está em {depois[0]}"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.copia.resolve().name.startswith("_prova"):
        ap.error("só em cópia _prova-*")
    if not o.so_comparar:
        r = g.p.rodar(o.copia, o.destino, {"bosque": fases()}, {"bosque": passos()}, base=g.can.BASE, ganchos={**g.pe.GANCHOS, **g.p.CAPITULO}, juntos=1, extra=g.pe.AJUDA + g.ULTIMA)
        print(*(x for z in r.values() for x in z if x.startswith("ERRO")), sep="\n")
    lidos = []
    for n in (1, 2):
        s = g.pe.do_bloco(o.destino / "bosque" / f"s{n}", n)
        if s is None:
            print(f"SEM PROVA: falta o save {n}")
            return 2
        lidos.append((g.pas.ler(s)["area"], fam.ler(s)["globais"].get(MARCA, 0)))
    print("com as árvores vivas:", lidos[0], "| mortas:", lidos[1])
    ruim = julgar(*lidos)
    print(*ruim or ["certo: preso com elas vivas, livre com elas mortas, sem perícia"], sep="\n")
    return 0 if not ruim else 2 if ruim[0].startswith("SEM PROVA") else 1


if __name__ == "__main__":
    sys.exit(main())
