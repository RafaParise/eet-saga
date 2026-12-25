#!/usr/bin/env python3
"""provar_visual.py - P58, numa COPIA: fotos de tres grupos de gente do jogo (BG1, BG2 e Icewind Dale) com capacetes e escudos diferentes.

Cria cada grupo em fila, pausa na hora (ninguem fala nem briga) e fotografa. A foto se confere a olho; a contagem e do auditar_fichas.py.
Uso: python3 ferramentas/provar_visual.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE   (~1 min)
Saida 0 = as tres fotos sairam; 2 = a partida nao acabou.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

GRUPOS = {"bg1": ("flam", "doomdur", "hurgan", "jardak", "knight", "neira"), "bg2": ("aesold", "amcst03", "ar18dwaf", "braiwa3", "pcapt06", "bhelm"),
          "iwd": ("12merc", "20kntvir", "40rangrm", "41cathin", "41vrassi", "51barud")}


def lua():
    solta = "if worldScreen:CheckIfPaused() then worldScreen:TogglePauseGame(true) end "
    passos = ""
    for i, (g, xs) in enumerate(GRUPOS.items()):
        cria = " ".join(r.eval_(f'CreateCreature("{x}",[{900 + 70 * k}.{560 + 45 * k}],0)') for k, x in enumerate(xs))
        some = " ".join(r.eval_(f'ActionOverride("{x}",DestroySelf())') for x in GRUPOS[list(GRUPOS)[i - 1]]) if i else ""
        passos += f"  {{1200, function() {solta}{some} {cria} end}},\n"
        passos += f"  {{9000, function() if not worldScreen:CheckIfPaused() then worldScreen:TogglePauseGame(true) end uvLog('foto {g}.') end}},\n"
    return r.MOTOR + "uvP = {\n" + passos + "  {1000, function() uvLog('fim') end},\n}\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for n in ("copia", "destino"):
        ap.add_argument(n, type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    a = ap.parse_args(argv)
    p.jogar(a, lua(), (v.ABRE + "".join(f"log:UVREF.foto.{g}[.] espera:2 foto:{g} " for g in GRUPOS) + "log:UVREF.fim").split(), 0)
    faltam = [g for g in GRUPOS if not (a.destino / "partida" / f"{g}.png").is_file()]
    print("faltou foto:" if faltam else "tres fotos em " + str(a.destino / "partida"), *faltam)
    return 2 if faltam else 0


if __name__ == "__main__":
    sys.exit(main())
