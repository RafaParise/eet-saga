#!/usr/bin/env python3
"""p174_vale.py - os consertos dos componentes 1470 (roteiros) e 1480 (conversas do Icewind Dale 1) estao no jogo montado? So leitura (P174; univo-core, 26/12/2026)

O 1470 e lido do proprio consertos_p174.tph (roteiro + marca de pronto). Do 1480 confere-se a marca que cada troca deixa no .dlg, e que o texto velho sumiu.
Uso: python3 p174_vale.py JOGO [--so 1470|1480]     ~10 s. Saida 0 = todos la; 1 = falta algum; 2 = nao mediu
"""
import argparse
import re
import sys
from pathlib import Path

import fixpack_vale as f

AQUI = Path(__file__).resolve().parent
LAF = re.compile(r"LAF P174_TROCA STR_VAR roteiro = ~([^~]+)~ pronto = ~([^~]+)~")
# conversa: (tem de estar; com numero = pelo menos tantas vezes, porque a conversa original ja usa o texto noutra fala; nao pode sobrar)
FALAS = {"dbaldemr": (['"ID9200_revealed"', '"cd_asked_baldemar_camp"'], ['"Know_Barb_Camp"']),
         "dedion": (['GlobalLT("Hjollder_Quest","GLOBAL",5)'], ['GlobalLT("Hjollder_Quest","GLOBAL",4)']),
         "dplanar": (['GlobalLT("Hjollder_Quest","GLOBAL",5)'], ['GlobalLT("Hjollder_Quest","GLOBAL",4)']),
         "dvexing": ([('GlobalGT("Kill_Innocent","GLOBAL",0)', 2)], ['GlobalGT("Kill_Innocent","GLOBAL",2)']),
         "dogre": ([("!Kit(LastTalkedToBy,Blackguard)", 3)], []),
         "dtarnelm": ([("EXIT", 12)], []),
         "ddenaini": ([("GOTO 19", 2)], []),
         "dvalesti": ([('SetGlobal("ArborQuestGiveN","GLOBAL",1)', 2)], []),
         "ddavin": (['AddXP2DA("ID1EX12H")'], ['AddXP2DA("ID1EX10H")']),
         "dharald": ([('SetGlobal("Harald_Story","GLOBAL",1)', 3)], [])}
# de fora: dhjollde (o conserto TIRA duas acoes e nao deixa marca propria)


def junto(t):
    return re.sub(r"\s+", "", t).lower()


def faltas(textos, regras):
    """[(nome, o que)] do que nao esta como o conserto deixa"""
    out = []
    for nome, (tem, nao) in regras.items():
        t = junto(textos.get(nome, ""))
        if not t:
            out.append((nome, "nao existe ou esta vazio"))
            continue
        vezes = [x if isinstance(x, tuple) else (x, 1) for x in tem]
        out += [(nome, f"falta {x} (pede {n}, tem {t.count(junto(x))})") for x, n in vezes if t.count(junto(x)) < n] + [(nome, "sobrou " + x) for x in nao if junto(x) in t]
    return out


def roteiros():
    return {r.lower(): ([re.sub(r"\\(.)", r"\1", p)], []) for r, p in LAF.findall((AQUI / "consertos_p174.tph").read_text(encoding="utf-8"))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--so", choices=["1470", "1480"])
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        print(f"nao e um jogo: {a.jogo}")
        return 2
    ruim = 0
    for num, ext, regras in (("1470", "bcs", roteiros()), ("1480", "dlg", FALAS)):
        if a.so in (None, num):
            fs = faltas(f.desmontar(a.jogo, list(regras), ext), regras)
            for n, o in fs:
                print(f"FALTA {num} {n}.{ext}: {o}")
            print(f"{num}: {len(regras) - len({n for n, _ in fs})} de {len(regras)} certos")
            ruim += len(fs)
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
