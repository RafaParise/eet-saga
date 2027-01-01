#!/usr/bin/env python3
"""provar_fim_no_cais.py - numa COPIA com o mod do Luth: o protagonista cai no conves e a equipe abre o caixote antes de a tela de fim vir (P22; pc-linux, 29/12/2026)

Passa pelos dois consertos da queda 20261229-015558-124088 de uma vez: o fim_de_jogo_no_vale.tph da EET (componente 2170: a partida acaba uns 6 s depois da morte) e o vivo.tph do Luth (nesses segundos,
o caixote e a narracao usam quem esta vivo). Comeca do save 'navio' que a prova do cais gravou NESTA copia: rodar provar_cais.py antes.
--conserto: numa copia sem o 2170, joga com o .tph posto e tirado do override (conteudo e data voltam).
Uso: ~/.cache/eet-vaga.sh python3 provar_fim_no_cais.py COPIA DESTINO [--base SAVE] [--conserto] [--so-comparar]      ~3 min (dois casos). OLHAR a foto fim
Saida 0 = o caixote e a narracao abriram com ele morto, nada caiu e a partida acabou; 1 = caiu, ou a partida seguiu; 2 = sem prova
"""
import argparse
import re
import signal
import sys
from pathlib import Path

import guarda_data as md
import provar_cais as c
import provar_saidas as q
import roteiro_consertado as rc

TPH = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/mods/univo_eet/lib/fim_de_jogo_no_vale.tph"
ROTEIROS = ("baldur", "baldur25", "bdbaldur")
CASOS = {"fica": "Ainda não", "parte": "Esperar a última noite"}  # a resposta a narracao: ficar, ou pedir a volta ainda com ele caido
SEGUNDOS = 30  # o relogio do Death Cam sao 6, e o caixote e a conversa param o tempo


# o que o clique no caixote faz (uvbau.baf): no save carregado o zoom e outro e o mouse errava o lugar (29/12); o clique de verdade e da provar_cais.py
ABRE = c.E('SetGlobal("UVLUTHB2","GLOBAL",1)') + " " + c.E('SetGlobal("UVGUARDA2","GLOBAL",1)')


# "Pronto" num bau do tipo bolsa deixa a tela da mochila aberta, com o jogo parado; o jogador a fecha, e aqui tambem (29/12: sem isto o relogio do jogo nunca andava)
FECHA = "if e:GetActiveEngine() ~= worldScreen and e:GetActiveEngine() ~= storeScreen then e:SelectEngine(worldScreen) uvLog('fecha a mochila') end"


def fases(resposta):
    return [(3000, "uvLog('comeca')"), (3000, "game:SelectAll() " + c.MIRA), (300, c.E("ActionOverride(Player1,Kill(Myself))") + " uvLog('morreu.')"), (300, ABRE + " uvLog('abre.')"),
            *((1000, f"uvLog('segue {k}') {FECHA} uvVe({k}) uvEscolhe('{resposta}')") for k in range(1, SEGUNDOS + 1)), (500, "uvLog('fim')")]


PASSOS = f"log:UVREF.abre[.] espera:3 foto:caixote clique:{c.b.co.PRONTO} espera:2 foto:narracao espera:36 foto:fim"


def julgar(log):
    """(saida, linhas)"""
    if "UVREF morreu." not in log:
        return 2, ["SEM PROVA: a partida nao chegou a morte dele"]
    d = log.split("UVREF morreu.")[1]
    if "(o jogo morreu)" in log:
        return 1, ["CAIU: o jogo fechou"]
    if "UVREF fim" in d:
        return 1, ["a partida seguiu com o protagonista morto"]
    if not re.search(r"UVREF segue \d", d):
        return 2, ["SEM PROVA: o relogio da prova nao andou depois da morte"]
    if "UVNARRAC,m_nValue=1" not in d:
        return 2, ["SEM PROVA: a partida acabou antes de o caixote fechar; nada se viu do narrador"]
    if "última noite" not in d:
        return 2, ["SEM PROVA: o caixote fechou, e a narracao nao abriu antes do fim"]
    return 0, ["com ele morto o caixote abriu, a narracao veio por quem esta vivo, nada caiu e a partida acabou"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--conserto", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    copia = a.copia.resolve()
    if not copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not a.so_comparar:
        tem = "#2170 " in (copia / "WeiDU.log").read_text(errors="replace")
        if not tem and not a.conserto:
            print("SEM PROVA: esta copia nao tem o componente 2170 (fim_de_jogo_no_vale.tph); --conserto joga com ele posto so na prova")
            return 2
        base = a.base or c.b.ultimo(a.destino.parent / "cais/partida/navio")
        if not base:
            print("SEM PROVA: falta o save 'navio' da prova do cais nesta copia")
            return 2
        novos = {} if tem else {n: b for n, (b, _t) in rc.consertar(copia, TPH, list(ROTEIROS)).items()}
        antes = {x: md.le(x) for x in (copia / "override").iterdir() if x.suffix.lower() == ".bcs" and x.stem.lower() in novos}
        from uma_saida import uma_saida  # da EET: o systemd manda dois SIGTERM, e o 2o cortava o finally
        signal.signal(signal.SIGTERM, uma_saida)  # parada no meio ainda devolve os roteiros; em 29/12 ela morreu sem devolver
        try:
            for x in antes:
                x.write_bytes(novos[x.stem.lower()])
            q.p.rodar(copia, a.destino, {k: fases(x) for k, x in CASOS.items()}, dict.fromkeys(CASOS, PASSOS), base=dict.fromkeys(CASOS, base), juntos=1, extra=q.TELA)
        finally:
            for x, b in antes.items():
                md.devolve(x, b)
    saidas = []
    for k in CASOS:
        reg = a.destino / k / "jogo.log"
        s, linhas = julgar(reg.read_text(encoding="utf-8", errors="replace") if reg.is_file() else "")
        print(*(f"{k}: {x}" for x in linhas), sep="\n")
        saidas.append(s)
    return 1 if 1 in saidas else max(saidas)


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
