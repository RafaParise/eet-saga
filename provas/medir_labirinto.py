#!/usr/bin/env python3
"""medir_labirinto.py - que gatilho enxerga quem esta no Labirinto? numa COPIA (P22; pc-linux, 29/12/2026)

Player2 vai para o Labirinto (SPWI813); Player1 fica solto. Uma criatura com um bloco por gatilho anota o que cada um responde de um e de outro, antes e durante.
Serve quem muda SO no preso. Uso: ~/.cache/eet-vaga.sh python3 medir_labirinto.py COPIA DESTINO [--so-comparar]      ~1 min e meio
Saida 0 = ha gatilho que serve; 1 = nenhum; 2 = sem prova
"""
import argparse
import re
import sys
import tempfile
from pathlib import Path

import provar_ida_ao_vale as t
import roteiro_consertado

E = t.r.eval_
OLHA = {"InMyArea": "InMyArea({q})", "InActiveArea": "InActiveArea({q})", "See": "See({q})", "Detect": "Detect({q})", "Range50": "Range({q},50)", "Range255": "Range({q},255)", "Exists": "Exists({q})",
        "IsActive": "IsActive({q})", "Helpless": "StateCheck({q},STATE_HELPLESS)", "HELD": "CheckStatGT({q},0,HELD)", "Selecionavel": "NumCreatureGT([PC],4)"}
QUEM = {1: "Player1", 2: "Player2"}
FICHA = "fciwdelm.cre"


def tph():
    b = ""
    for n, g in OLHA.items():
        for k, q in QUEM.items():
            for nao, v in (("", 1), ("!", 0)):
                b += f'IF\n  {nao}{g.format(q=q)}\n  !Global("UVM{n[:9]}{k}","GLOBAL",{v})\nTHEN\n  RESPONSE #100\n    SetGlobal("UVM{n[:9]}{k}","GLOBAL",{v})\n    Continue()\nEND\n\n'
    return f"""COPY_EXISTING ~{FICHA}~ ~override/uvmede.cre~
  WRITE_ASCIIE 0x248 ~uvmede~ #8
  WRITE_ASCIIE 0x250 ~~ #8
  WRITE_ASCIIE 0x258 ~~ #8
  WRITE_ASCIIE 0x260 ~~ #8
  WRITE_ASCIIE 0x268 ~~ #8
  WRITE_ASCIIE DEATHVAR ~uvmede~ #32
  WRITE_ASCIIE DIALOG ~~ #8
<<<<<<<< .../uvmede.baf
{b}>>>>>>>>
COPY ~.../uvmede.baf~ ~.../uvmede.baf~
COMPILE ~.../uvmede.baf~
"""


def fases():
    diz = lambda m: f"uvLog('{m}' " + "".join(f".. ' {n}{k}=' .. Infinity_GetScriptVarInt('UVM{n[:9]}{k}')" for n in OLHA for k in QUEM) + ")"  # noqa: E731
    x = [f for f in t.extras(False, False) if f[1]]
    x += [(12000, "game:SelectAll() uvC:MoveToArea('BG1001')"), (5000, "C:CreateCreature('uvmede') game:CenterOnGroupLeader()"), (2000, diz("SOLTO")), (9000, E('ActionOverride(Player2,ReallyForceSpellRES("spwi813",Player2))')), (2000, diz("PRESO")), (500, "uvLog('visto.')")]
    return [*x, (4000, "uvLog('fim')")]


def lua():
    return t.r.MOTOR + t.vi.conv.FALA + t.MENUS + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def julgar(log):
    """gatilhos que servem, ou None sem prova"""
    v = {m: dict(re.findall(r"(\w+)=(-?\d+)", z)) for m, z in re.findall(r"UVREF (SOLTO|PRESO) (.*)", log)}
    if set(v) != {"SOLTO", "PRESO"}:
        return None, v
    return [n for n in OLHA if v["SOLTO"][n + "1"] == v["PRESO"][n + "1"] == v["SOLTO"][n + "2"] != v["PRESO"][n + "2"]], v


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    a.base, a.equipe = t.BASE, t.equipe()
    if not a.so_comparar:
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "m.tph"
            f.write_text(tph(), encoding="utf-8")
            novo = roteiro_consertado.consertar(a.copia, f, [], juntos=[FICHA], outros=["uvmede.bcs", "uvmede.cre"])
        lugar = {n: a.copia / "override" / n for n in ("uvmede.bcs", "uvmede.cre")}
        try:
            for n, f in lugar.items():
                f.write_bytes(novo[n][0])
            t.p.jogar(a, lua(), (t.v.ABRE + "log:UVREF.PRESO foto:preso log:UVREF.visto[.] log:UVREF.fim").split(), 4)
        finally:
            for f in lugar.values():
                f.unlink(missing_ok=True)
    serve, v = julgar((a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace"))
    for m, z in v.items():
        print(m, " ".join(f"{k}={x}" for k, x in z.items()))
    print("SEM PROVA" if serve is None else f"servem: {serve or 'nenhum'}")
    return 2 if serve is None else int(not serve)


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
