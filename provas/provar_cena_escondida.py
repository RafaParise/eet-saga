#!/usr/bin/env python3
"""provar_cena_escondida.py - numa COPIA: a cena que abre conversa com a interface escondida deixa a trava armada? (P82; pc-linux, 26/12/2026)

interface_escondida.py acha 13 roteiros assim. Aqui a equipe vai a area, as variaveis da cena sao postas, a conversa e respondida sozinha (sempre a ultima resposta: a primeira ficou dando voltas nas perguntas), e depois dela o jogador pausa e despausa duas vezes.
A biblioteca com a funcao uvConvDivida (univo-core) diz a conta do motor (CScreenWorld+0xb08): acima de 0 com a barra a vista e a trava armada; a despausa seguinte leva a barra embora.
Uso: ~/.cache/eet-vaga.sh python3 provar_cena_escondida.py COPIA DESTINO --cena 50cvenl0 [--so BIBLIOTECA.so] [--so-comparar]     ~2 min
Saida 0 = barra a vista ate o fim e conta em 0; 1 = sobrou conta ou a barra sumiu; 2 = sem prova (a conversa nao abriu)
"""
import argparse
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

import provar_contrafeiticos as cf
import provar_divida_interface as div
import provar_ida_ao_vale as t

import convidados  # noqa: E402  (o caminho da EET entra pelos de cima)

E, mm = t.r.eval_, cf.mm
MEDIDOR = convidados.compilar()  # a mesma do jogo de verdade: a de medida, feita em 26/12, ficou velha e a funcao uvConvDivida ja esta na fonte
# cena: (area, onde a equipe espera, o que poe a cena para andar)
CENAS = {"50cvenl0": ("IW5000", (2150, 823), ('SetGlobal("5000_ZOMBIE_DEAD","GLOBAL",5)', 'SetGlobal("ZOMBIE_ATTACK","IW5000",1)')),
         "ildrgtlk": ("ID9604", None, ()),  # a propria area a comeca na chegada
         "60c6000a": ("IW6000", (864, 1500), ())}  # a conversa do Oswald a comeca sozinha; chamada tambem pelo console, ela rodou duas vezes (27/12)


def fases(cena):
    area, ponto, arma = CENAS[cena]
    todos = lambda acao: " ".join(E(f"ActionOverride(Player{i},{acao})") for i in range(1, 6))  # noqa: E731
    pausa = "worldScreen:TogglePauseGame(true)"
    # o console (uvC) so nasce no primeiro comando
    return [(5000, E('SetGlobal("UVCENA","GLOBAL",1)')), (3000, f"uvAcha = {{}} uvUltima = true uvLog('viaja') game:SelectAll() uvC:MoveToArea('{area}')"),
            *([(3000, todos(f"JumpToPoint([{ponto[0]}.{ponto[1]}])"))] if ponto else []), (3000, "game:SelectAll() game:CenterOnGroupLeader() uvLog('chegou')"), (3000, "uvLog('arma') " + " ".join(map(E, arma))),
            (70000 if cena == "60c6000a" else 40000, "uvLog('depois da cena')"), *[(4000, f"uvLog('{x}') {pausa}") for x in ("pausa", "despausa", "pausa", "despausa")], (8000, "uvLog('ainda aqui')"), (4000, "uvLog('fim')")]


def lua(cena):
    vivo = t.PULSO.replace("Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 and ", "").replace("uvN > %d and ", "")
    return t.r.MOTOR + t.vi.conv.FALA + vivo + t.MENUS + div.MEDE + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases(cena)) + "}\n"


def julgar(log):
    """(saida, o que dizer)"""
    i = log.find("UVREF viaja")
    d = log[i:] if i >= 0 else ""
    if "UVREF ERRO" in log:
        return 2, "SEM PROVA: " + log[log.index("UVREF ERRO"):].splitlines()[0]
    if "Push WORLD_DEATH" in log or "Push DEATH" in log:
        return 2, "SEM PROVA: o heroi morreu"
    if "menu Push WORLD_DIALOG" not in d and "UVREF responde" not in d:
        return 2, "SEM PROVA: a conversa da cena nao abriu"
    contas = [int(x) for x in re.findall(r"UVREF divida (-?\d+) ", d)]
    if not re.search(r"UVREF fim\b", d):
        ultima = (re.findall(r"UVREF (depois da cena|pausa|despausa|ainda aqui)", d) or ["a conversa"])[-1]
        if not contas or not contas[-1]:  # a trava precisa de conta acima de 0; com o heroi morto a barra tambem some (Icasaracht, 27/12)
            return 2, f"SEM PROVA ate o fim: parou depois de {ultima} com a conta em 0; nao e a trava, olhar a ultima foto (heroi morto? tempo acabou?)"
        return 1, f"a barra sumiu depois de: {ultima} (contas {contas})"
    if contas and contas[-1]:
        return 1, f"barra a vista, mas sobrou conta {contas[-1]} (contas {contas})"
    return 0, f"barra a vista ate o fim, conta em 0 (contas {contas or 'sem mudanca'})"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--cena", choices=CENAS, required=True)
    ap.add_argument("--so", type=Path, default=MEDIDOR)
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        os.environ["UVABRIU_SO"] = str(a.so)
        with tempfile.TemporaryDirectory() as tmp:  # o heroi do save-base tem 12 de vida: os lobos da chegada o mataram na 1a tentativa
            forte = Path(tmp) / "base"
            shutil.copytree(a.base, forte)
            gam = t.v.gam_de(forte)
            gam.write_bytes(mm.forte(gam.read_bytes()))
            a.base = forte
            passos = t.v.ABRE + "log:UVREF.chegou foto:chegou log:UVREF.arma espera:9 foto:cena1 espera:9 foto:cena2 log:UVREF.depois.da.cena foto:depois espera:22 foto:fim log:UVREF.fim"
            t.p.jogar(a, lua(a.cena), passos.split(), 4)
    s, diz = julgar((a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace"))
    print(f"{a.cena}: {diz}")
    return s


if __name__ == "__main__":
    sys.exit(main())
