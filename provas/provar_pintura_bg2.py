#!/usr/bin/env python3
"""provar_pintura_bg2.py - P127: só o trecho da captura do BG2, a partir do save de Dragonspear que o caso `vida` do provar_pintura_item.py deixou. Numa CÓPIA; 1 partida, 1 min 40 s.

Uma pessoa sai para dar lugar à Imoen, a equipe é capturada, a Pessoa F veste de novo o elmo e a espada, e a tinta tem de estar nela, e só nela, no save.
Uso: python3 provar_pintura_bg2.py COPIA DESTINO [--save PASTA_DO_SAVE]      Saída 0 = certo na AR0602; 1 = não; 2 = sem vaga ou sem save."""
import argparse
import struct
import subprocess
import sys
from pathlib import Path

import provar_pintura_item as v

VIDA = Path.home() / "Jogos/_fotos-provas/pintura-item/vida/dragonspear"


def gam(pasta):
    return next(x for x in pasta.iterdir() if x.name.lower() == "baldur.gam")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--save", type=Path)
    a = ap.parse_args(argv)
    saves = [a.save] if a.save else [x for x in VIDA.glob("*") if x.is_dir()]
    saves = [x for x in saves if gam(x).read_bytes()[0x58:0x5A] == b"BD"]
    if not saves or int(subprocess.run(["pgrep", "-xc", "BaldursGateII"], capture_output=True, text=True).stdout or 0) >= 3:
        print("sem save de Dragonspear (rodar antes o caso vida) ou 3 partidas abertas")
        return 2
    base = max(saves, key=lambda x: struct.unpack_from("<I", gam(x).read_bytes(), 8)[0])
    f = v.fases_vida()
    f = [(1200, "uvLog('comeca')")] + f[next(k for k, x in enumerate(f) if "UVT0" in x[1]):]
    passos = f"pula:UVREF.capturada$ log:UVREF.sombras$ log:UVREF.sombras$ espera:0.4 saves:sombras,0 foto:sombras tecla:i espera:1 foto:sombras-inv tecla:i {v.p.FIM}"
    v.p.rodar(a.copia, a.destino, {"bg2": f}, {"bg2": passos}, base=base, juntos=1, ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"})
    for x in (a.destino / "bg2/sombras").glob("*pida*"):
        g = gam(x).read_bytes()
        if g[0x58:0x5E] == b"AR0602":
            tinta = {c[0x280:0x2A0].split(b"\0")[0].decode(): set(v.tintas_da_peca(c).values()) for c in v.equipe(g)}
            print("AR0602:", tinta)
            return int({k for k, t in tinta.items() if t} != {"UVT4"} or tinta["UVT4"] != {v.AZUL, v.VERDE})
    print("a equipe não chegou à AR0602")
    return 1


if __name__ == "__main__":
    sys.exit(main())
