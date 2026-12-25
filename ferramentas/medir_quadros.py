#!/usr/bin/env python3
"""medir_quadros.py - P20, numa COPIA: quadros por segundo em lugares de cada jogo, contando cada desenho da tela do mundo.

Vai a cada area com a equipe, espera carregar e conta por 6 segundos. Mede dentro da tela virtual (1280x720, limite de 60).
Uso: python3 ferramentas/medir_quadros.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--minimo 30] [--noite] [--so-comparar]   (~1,5 min)
Saida 0 = todas no minimo; 1 = alguma abaixo; 2 = a partida nao acabou.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

AREAS = {"BG0100": "Portao de Baldur", "AR0700": "Athkatla, Calcadao", "AR2000": "Trademeet", "ID4000": "Mao Decepada, IWD1"}


NOITE = {"BG4800": "Nashkel a noite", "BG2600": "Fortaleza da Vela a noite", "AR2000": "Trademeet a noite"}
CENTRO = {"BG4800": (1900, 1500), "BG2600": (1900, 1500), "AR2000": (1900, 1500)}  # a passagem deixa a equipe no canto escuro do mapa


def lua(lugares=AREAS):
    ev = r.eval_
    fases = [(1500, ev('SetGlobal("UVPROVA","GLOBAL",1)'))]
    if lugares is NOITE:
        fases.append((1500, ev("DayNight(MIDNIGHT)")))
    for a in lugares:
        fases.append((9000 if lugares is AREAS else 6000, f"game:SelectAll() uvC:MoveToArea('{a}')"))
        if lugares is NOITE:
            x, y = CENTRO[a]
            fases.append((5000, ev("Explore()") + "".join(" " + ev(f"ActionOverride(Player{n},JumpToPoint([{x}.{y}]))") for n in range(1, 7)) + " " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)")))
        fases += [(6000, "uvConta, uvDe = 0, Infinity_GetClockTicks()"),
                  (500, f"uvLog('quadros {a} ' .. string.format('%.1f', uvConta * 1000 / (Infinity_GetClockTicks() - uvDe)))")]
    fases.append((1000, "uvLog('fim')"))
    motor = r.MOTOR + "uvConta, uvDe = 0, 0\nlocal uvAntes = uvTick\nfunction uvTick() uvConta = uvConta + 1 return uvAntes() end\n"
    return motor + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases) + "}\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--minimo", type=float, default=30)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--noite", action="store_true", help="tres mapas a meia-noite, para comparar com e sem os mapas noturnos")
    a = ap.parse_args(argv)
    lugares = NOITE if a.noite else AREAS
    if not a.so_comparar:
        p.jogar(a, lua(lugares), (v.ABRE + "".join(f"log:UVREF.quadros.{x} log:UVREF.quadros.{x} foto:{x} " for x in lugares) + "log:UVREF.fim").split(), 5)
    achou = dict(re.findall(r"UVREF quadros (\w+) ([\d.]+)", (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")))
    if set(achou) != set(lugares):
        print("SEM PROVA: faltou medir", *sorted(set(lugares) - set(achou)))
        return 2
    for x, q in achou.items():
        print(f"{lugares[x]} ({x}): {q} quadros por segundo")
    return int(min(map(float, achou.values())) < a.minimo)


if __name__ == "__main__":
    sys.exit(main())
