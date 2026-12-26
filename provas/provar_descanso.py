#!/usr/bin/env python3
"""provar_descanso.py - o botão de descansar é recusado por causa do giro dos talentos (UVQGIRO)? numa CÓPIA (P234; pc-linux, 26/12/2026)

Em 26/12, na candidata, duas casas vazias responderam "Você não pode descansar agora" e na montagem anterior a mesma casa dormiu, com a área igual byte a byte.
Aqui, numa casa de Beregost, a equipe clica em descansar 30 vezes em instantes variados. "ligado" = o jogo como está; "parado" = o relógio UVQGIRO adiantado, para os blocos não rodarem.
Clique que dormiu anda 8 horas; o recusado não anda. A hora sai do log do jogo (SetGlobalTimer guarda a hora do momento).
Uso: ~/.cache/eet-vaga.sh python3 provar_descanso.py COPIA DESTINO [--so-comparar]      2 partidas de ~4 min
Saída 0 = nenhuma recusa com o giro ligado; 1 = houve recusa; 2 = faltou clique medido
"""
import argparse
import re
import sys
from pathlib import Path

import provar_saidas as q

p, E = q.p, q.E
CASA, VEZES, HORA = "BG3344", 30, 4500
CASOS = ("ligado", "parado")


def fases(caso):
    out = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (3000, f"game:SelectAll() uvC:MoveToArea('{CASA}')"), (9000, "uvLog('chegou.')")]
    if caso == "parado":
        out += [(1500, E('SetGlobalTimer("UVQGIRO","GLOBAL",9999999)'))]
    for i in range(VEZES):  # o intervalo muda 70 ms por vez, para o clique correr por todo o segundo do giro
        out += [(6000 + 70 * i, E(f'SetGlobalTimer("UVR{i:02d}","GLOBAL",1)')), (500, "e:GetActiveEngine():OnRestButtonClick()")]
    return out + [(9000, E(f'SetGlobalTimer("UVR{VEZES:02d}","GLOBAL",1)')), (2000, "uvLog('fim')")]


def passos(caso):
    """uma espera por fase: o foto_jogo.py encerra a partida se uma linha do log demora mais de 40 s (26/12, parou no 3º clique)"""
    n = len(fases(caso))
    return "log:UVREF.chegou[.] foto:casa " + " ".join(f"log:UVREF.fase.{i}[.]" + " foto:meio" * (i == n // 2) for i in range(4, n + 1)) + " log:UVREF.fim foto:fim"


def ler(log):
    """[dormiu?] de cada clique medido, na ordem"""
    h = {int(i): int(v) for i, v in re.findall(r"m_sGlobalName=UVR(\d\d),m_nValue=(\d+)", log)}
    return [h[i + 1] - h[i] >= 7 * HORA for i in range(VEZES) if i in h and i + 1 in h]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.copia.resolve().name.startswith("_prova"):
        ap.error("só em cópia _prova-*")
    if not o.so_comparar:
        for c in CASOS:
            for z in p.rodar(o.copia.resolve(), o.destino, {c: fases(c)}, {c: passos(c)}, base={c: p.BASE}, juntos=1, extra=q.TELA, ganchos=p.CAPITULO).values():
                print(f"== {c}", *(y[:200] for y in z if y.startswith(("ERRO", "nao"))), sep="\n   ")
    r = {c: ler((o.destino / c / "jogo.log").read_text(encoding="utf-8", errors="replace")) for c in CASOS}
    for c, x in r.items():
        print(f"{c}: {len(x)} cliques medidos, {x.count(False)} recusados | {''.join('.' if y else 'R' for y in x)}")
    return 2 if any(len(x) < VEZES for x in r.values()) else int(False in r["ligado"])


if __name__ == "__main__":
    sys.exit(main())
