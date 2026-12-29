#!/usr/bin/env python3
"""provar_fim_de_jogo.py - numa COPIA: o protagonista morre; o jogo acaba, mesmo se a equipe sai da area logo depois?

O Death Cam (cdtweaks 3300) liga em toda area o sinal "o protagonista pode morrer" e passa o fim de jogo para o baldur.bcs: StateCheck(Player1,STATE_REALLY_DEAD) arma um relogio de 6 s. Corpo que ficou para tras
nao tem area. Em 29/12, no Icewind Dale, a partida seguiu com o heroi morto e a conversa seguinte, com ele, derrubou o jogo (queda 20261229-015558-124088): a cancela do iwd1_eet no baldur.bcs fica acima do Death Cam.
--conserto joga com o fim_de_jogo_no_vale.tph, posto e tirado do override. vale-todos: a equipe inteira morre.
vale-grava e bg-grava: ninguem morre; o relogio da gravacao por intervalo (cdtweaks 3354, 15 min) e posto em 1 s, e a vaga tem de ser usada.
Uso: ~/.cache/eet-vaga.sh python3 -u provar_fim_de_jogo.py COPIA DESTINO --vale SAVE_NO_VALE --bg SAVE_NO_BG [--conserto] [--casos vale-fica,vale-sai] [--so-comparar]      ~1 min por caso
Saida 0 = o jogo acabou (ou gravou) em todos; 1 = em algum a partida seguiu com o heroi morto, ou nao gravou; 2 = sem prova: a partida nao chegou la.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import prova_rapida as p  # noqa: E402

CASOS = {"vale-fica": None, "vale-sai": "ID1000", "bg-fica": None, "bg-sai": "BG2600", "vale-todos": None, "vale-grava": None, "bg-grava": None}
GRAVA = """uvA('RealSetGlobalTimer("A7-IntervalSaveTimer","GLOBAL",1)') uvLog('relogio')"""
TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/fim_de_jogo_no_vale.tph"
ROTEIROS = ("baldur", "baldur25", "bdbaldur")
SEGUNDOS = 16  # o relogio do Death Cam sao 6


def fases(sai, ms, todos=False, grava=False):
    if grava:
        return [(3000, "uvLog('comeca')"), (1000, GRAVA), *((1000, f"uvLog('segue {k}')") for k in range(1, SEGUNDOS + 1)), (500, "uvLog('fim')")]
    fs = [(3000, "uvLog('comeca')"), (ms if sai else 1000, " ".join(f"uvA('Kill(Player{k})')" for k in range(1, 7 if todos else 2)) + " uvLog('morreu')")]
    if sai:
        fs.append((1000, f"uvC:MoveToArea('{sai}') uvLog('saiu')"))
    return fs + [(1000, f"uvLog('segue {k} ' .. tostring(currentAreaResref or '?'))") for k in range(1, SEGUNDOS + 1)] + [(500, "uvLog('fim')")]


def julgar(log):
    """acabou | seguiu | gravou | nao gravou | sem prova"""
    if "UVREF relogio" in log:
        depois = log.split("UVREF relogio")[1]
        return "gravou" if "=A7-INTERVALSAVESLOT," in depois.upper() else "nao gravou" if "UVREF fim" in depois else "sem prova"
    if "UVREF morreu" not in log:
        return "sem prova"
    return "seguiu" if "UVREF fim" in log else "acabou" if re.search(r"UVREF segue \d", log) else "sem prova"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--vale", type=Path)
    ap.add_argument("--bg", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--ms", type=int, default=100, help="tempo entre a morte e a saida")
    ap.add_argument("--conserto", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    quais = o.casos.split(",")
    if not o.so_comparar:
        base = {c: o.vale if c.startswith("vale") else o.bg for c in quais}
        novos = {}
        if o.conserto:
            import roteiro_consertado as rc
            novos = {n: b for n, (b, _) in rc.consertar(o.copia, TPH, list(ROTEIROS)).items()}
        antes = {x: x.read_bytes() for x in (o.copia / "override").iterdir() if x.suffix.lower() == ".bcs" and x.stem.lower() in novos}
        try:
            for arq in antes:
                p.troca(arq, novos[arq.stem.lower()])
            p.rodar(o.copia, o.destino, {c: fases(CASOS[c], o.ms, c.endswith("todos"), c.endswith("grava")) for c in quais}, {c: f"log:UVREF.{'relogio' if c.endswith('grava') else 'morreu'} espera:24 foto:fim" for c in quais}, base=base, juntos=1, prazo=200)
        finally:
            for arq, b in antes.items():
                p.troca(arq, b)
    ruim = set()
    for c in quais:
        arq = o.destino / c / "jogo.log"
        v = julgar(arq.read_text(encoding="utf-8", errors="replace") if arq.is_file() else "")
        ruim.add(v)
        print(f"{c}: {v}")
    return 1 if ruim & {"seguiu", "nao gravou"} else 2 if "sem prova" in ruim else 0


if __name__ == "__main__":
    sys.exit(main())
