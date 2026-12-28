#!/usr/bin/env python3
"""provar_avisos_passagens.py - P285, numa COPIA com avisos_passagens.tph: cada passagem sem volta avisa quando deve, uma vez so, e cala antes disso.

Visita os seis lugares duas vezes: na 1a volta a condicao do enredo falta (as tres com condicao tem de ficar caladas), na 2a ela existe. Fotos.
As duas notas que saem dentro de conversa (Saradush e o voo de Oswald) NAO passam por aqui: a chegada do dirigivel e uma cena, e nela o relogio da prova para.
Uso: python3 provar_avisos_passagens.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~3 min)
Saida 0 = certo; 1 = faltou, repetiu ou veio cedo; 2 = a partida nao acabou.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

LIVRES = (("BG5506", "UVPASS1"), ("AR0603", "UVPASS3"), ("BD4600", "UVPASS6"))
PRESOS = (("BG2608", "UVPASS2"), ("ID1000", "UVPASS5"), ("AR2300", "UVPASS4"))  # so com o enredo no ponto
ROTA = [a for a, _ in LIVRES + PRESOS]


def le(quando):
    return " ".join(f"uvLog('{quando} {m}=' .. tostring(Infinity_GetScriptVarInt('{m}')))" for _, m in LIVRES + PRESOS)


def fases():
    ev = r.eval_
    vai = [(7000, f"game:SelectAll() uvC:MoveToArea('{a}') uvLog('sala {a}')") for a in ROTA]
    poe = " ".join(ev(x) for x in ('SetGlobal("Chapter","GLOBAL",6)', 'SetGlobal("Join_Posse","GLOBAL",3)', 'SetGlobal("Supply_Quest","GLOBAL",2)',
                                   'GiveItemCreate("miscbi",Player1,1,0,0)'))
    # o capitulo sai do 6 na 1a volta: o save-base pode ja estar nele
    return [(1500, ev('SetGlobal("UVPROVA","GLOBAL",1)') + " " + ev('SetGlobal("Chapter","GLOBAL",5)'))] + vai + [(2500, le("antes")), (2500, poe)] + vai + [
        (2500, le("depois")), (1000, "uvLog('fim')")]


def lua():
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    n = len(ROTA)
    t = "".join(f"log:UVREF.fase.{i}[.] espera:4 foto:a-{a} " for i, a in enumerate(ROTA, 2))
    return (v.ABRE + t + "".join(f"log:UVREF.fase.{i}[.] espera:4 foto:b-{a} " for i, a in enumerate(ROTA, n + 4)) + "log:UVREF.fim").split()


def comparar(log):
    def valor(quando, m):
        x = re.search(rf"UVREF {quando} {m}=(\d+)\b", log)
        return int(x[1]) if x else None
    ruim = [f"{a}: sem aviso na 1a visita ({m})" for a, m in LIVRES if valor("antes", m) != 1]
    ruim += [f"{a}: avisou antes da hora, ou sem leitura ({m})" for a, m in PRESOS if valor("antes", m) != 0]
    ruim += [f"{a}: sem aviso com o enredo no ponto ({m})" for a, m in LIVRES + PRESOS if valor("depois", m) != 1]
    return ruim + [f"{a}: o aviso repetiu" for a, m in LIVRES + PRESOS if len(re.findall(rf"m_sGlobalName={m},m_nValue=1\b", log)) > 1]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        p.jogar(a, lua(), passos(), 5)
    arq = a.destino / "partida" / "jogo.log"
    log = arq.read_text(encoding="utf-8", errors="replace") if arq.exists() else ""
    if "UVREF fim" not in log:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    ruim = comparar(log)
    print(*ruim or ["os seis avisos vieram na hora, uma vez cada"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
