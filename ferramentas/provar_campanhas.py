#!/usr/bin/env python3
"""provar_campanhas.py - VELHA (28/12): sod, soa, iwd1 e iwd2 nao gravam mais save no 1o instante (componente 1210); usar provar_save_inicial.py. comeca um jogo novo em CADA campanha do menu e confere, no save que o proprio jogo grava, em que area o
personagem esta (P1 e P2). So abre o jogo (foto_jogo.py, perfil de mentira): nada muda na pasta dele.

Uso: python3 ferramentas/provar_campanhas.py JOGO DESTINO [CAMPANHA...] [--so-comparar]     (sem CAMPANHA: todas, duas de cada vez)
Fotos em DESTINO/CAMPANHA/{menu,fim}.png. Saida 0 = todas comecaram na area certa.
"""
import argparse
import concurrent.futures
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as f  # noqa: E402
import prova_rapida as rapida  # noqa: E402

# campanha: (altura na lista da LeUI em 1280x720, areas em que o jogo novo pode comecar)
AREAS = {"bg1": r"BG2600", "sod": r"BD0120", "soa": r"AR0602", "tob": r"AR4000", "iwd1": r"ID0000", "iwd2": r"IW0000", "bp1": None, "bp2": None}
CAMPANHAS = {n: (y, AREAS[n]) for n, y in f.ALTURA.items()}
# o Black Pits nao grava save sozinho no comeco: vale a marca que so a abertura dele poe no log
MARCAS = {"bp1": "BPINTRO,m_nValue=3", "bp2": "OHB_BP2_CAPTURE,m_nValue=1"}


def passos(y):
    return (f"{f.MENU} clique:888,469 espera:3 clique:427,{y} espera:5 tecla:Escape espera:2.5 foto:menu {f.CRIAR} heroi:4 {f.APARENCIA} "
            f"{f.JOGAR} tecla:Escape espera:5 tecla:Escape espera:5 tecla:Escape espera:14 foto:fim saves:save,0").split()


def areas(pasta):
    """a area do protagonista em cada save da pasta"""
    out = []
    for p in sorted(Path(pasta).glob("*/")):
        for g in p.iterdir():
            if g.name.lower() == "baldur.gam":
                b = g.read_bytes()
                o, n = struct.unpack_from("<II", b, 0x20)
                if n:
                    out.append(b[o + 0x18:o + 0x20].split(b"\0")[0].decode("latin-1").upper())
    return out


def uma(jogo, destino, nome):
    # processo a parte: o foto_jogo mexe em sinais, que so a linha principal pode
    shutil.rmtree(destino / nome, ignore_errors=True)
    rapida.jogar([sys.executable, str(Path(f.__file__)), str(jogo), str(destino / nome), "--sem-depuracao", *passos(CAMPANHAS[nome][0])], 280)


def julgar(nome, vistas, log=""):
    if nome in MARCAS:
        return MARCAS[nome] in log
    return bool(vistas) and all(re.fullmatch(CAMPANHAS[nome][1], a) for a in vistas)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("campanhas", nargs="*", metavar="CAMPANHA", help=" ".join(CAMPANHAS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    nomes = a.campanhas or list(CAMPANHAS)
    if set(nomes) - set(CAMPANHAS):
        ap.error("campanhas: " + " ".join(CAMPANHAS))
    if not a.so_comparar:
        with concurrent.futures.ThreadPoolExecutor(2) as fila:
            list(fila.map(lambda n: uma(a.jogo, a.destino, n), nomes))
    ruim = 0
    for n in nomes:
        v = areas(a.destino / n / "save")
        log = a.destino / n / "jogo.log"
        ok = julgar(n, v, log.read_text(errors="replace") if log.is_file() else "")
        ruim += not ok
        print(f"{n}: {'ok' if ok else 'FALHOU'} {', '.join(v) or ('marca no log: ' + MARCAS[n] if n in MARCAS else 'sem save')}")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
