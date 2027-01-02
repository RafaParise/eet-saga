#!/usr/bin/env python3
"""provar_bebida_histachii.py - P82, em partida, numa COPIA: a mesa de raizes do laboratorio (IW6102, Icewind Dale 2) faz a bebida, ou a missao do Nheero para?

Relato publico (IWD2_EET, PR 33, 27/09/2026, nao testado em jogo pelo autor; entrada-duet/FONTES-MODS-VERSAO-DE-HOJE.md): o roteiro 61PBREWT, preso ao recipiente RootTable, "so rodaria com a armadilha".
Duvida nossa: os recipientes dos jogos comprados com os mesmos campos (altar do AR3001, altares do ID9801) dependem do roteiro correr sozinho.
  controle   missao em 5 e a mesa sem a raiz modificada: a missao fica em 5
  mesa       tira a raiz comum e poe a modificada (5 > 6), da o sinal da alavanca, a bebida fraca se forma (6 > 7), troca a raiz pela comum (7 > 8)
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_bebida_histachii.py COPIA DESTINO --base SAVE [--so-comparar]     (1 a 3 min cada caso)
Saida 0 = a missao anda sozinha; 1 = parou; 2 = sem prova.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402

E, AREA, MISSAO = pn.E, "IW6102", "61NheeroMissionQuest"
VAI = f"if not uvC then uvC = C or CLUAConsole:new() end uvC:MoveToArea('{AREA}')"
# a mesa nasce com a raiz comum (z6genmr), e o 1o bloco do 61PBREWT pede que ela NAO esteja la: por a modificada sem tirar a comum nunca anda (02/01/2027: a 1 da zero foi so isso)
PASSOS = [("raiz", ['ActionOverride("RootTable",DestroyItem("z6genmr"))', 'ActionOverride("RootTable",CreateItem("z6genmm",1,0,0))'], 6),
          ("bebida", ['OpenDoor("AR6102_Lever2")', f'SetGlobal("BrewTime","{AREA}",1)'], 7),
          ("troca", ['ActionOverride("RootTable",DestroyItem("z6genmm"))', 'ActionOverride("RootTable",CreateItem("z6genmr",1,0,0))'], 8)]


# o roteiro de um recipiente corre devagar: na _prova-final-s a missao chegou a 7 depois da leitura dos 6 s, e a prova disse PAROU (02/01/2027).
# A bebida pede duas voltas dele (a pocao se forma, a missao anda): cada passo e lido cinco vezes, de 6 em 6 s, e vale a ultima. O controle espera o mesmo.
LEITURAS = 5


def fases(passos):
    le = f"uvLog('%s ' .. uvLe('{MISSAO}'))"
    out = [(1500, "uvLog('comeca')"), (6000, VAI), (800, E(f'SetGlobal("{MISSAO}","GLOBAL",5)')), (4000, le % "chegou")]
    for nome, acoes, _ in passos:
        out += [(500, E(a)) for a in acoes] + [(6000, le % nome)] * LEITURAS
    return out + [(6000, le % "depois")] * LEITURAS + [(500, "uvLog('fim')")]


CASOS = {"controle": [], "mesa": PASSOS}


def julgar(linhas, passos):
    v = {m[1]: int(m[2]) for x in linhas if (m := re.fullmatch(r"([\w-]+) (\d+)", x))}
    if "fim" not in linhas or v.get("chegou") != 5:
        return 2, f"SEM PROVA: {v}"
    for nome, _, certo in passos:
        if v.get(nome) != certo:
            return 1, f"PAROU em '{nome}': a missao esta em {v.get(nome)}, devia estar em {certo}"
    fim = passos[-1][2] if passos else 5
    return (0, f"missao em {fim}, como devia") if v.get("depois") == fim else (1, f"a missao acabou em {v.get('depois')}, devia ser {fim}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        p.rodar(a.copia.resolve(), a.destino, {n: fases(x) for n, x in CASOS.items()}, dict.fromkeys(CASOS, "log:UVREF.fim " * 6), base=a.base, juntos=1, prazo=420)
    saidas = []
    for n, x in CASOS.items():
        log = a.destino / n / "jogo.log"
        linhas = [z.split("UVREF ", 1)[1].strip() for z in log.read_text(errors="replace").splitlines() if "UVREF " in z] if log.is_file() else []
        s, texto = julgar(linhas, x)
        print(f"{n:9} {texto}")
        saidas.append(s)
    if saidas[0]:  # sem o controle em 0, o outro nao diz nada
        return 2
    return max(saidas)


if __name__ == "__main__":
    sys.exit(main())
