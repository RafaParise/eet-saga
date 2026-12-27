#!/usr/bin/env python3
"""jogo_dos_testes.py - copia fixa do jogo, so para os testes lerem: ~/Jogos/_teste-limpo (pc-linux, 27/12/2026)

As copias _prova-* ficam com o conserto dentro enquanto uma partida roda nelas, e o teste que as le reprova sem defeito (EET, 27/12, test_cenas_sem_brecha).
O nome nao comeca com _prova-, entao nenhuma prova aceita mexer aqui. Copia por reflink, sem ocupar disco: chitin.key, data, lang e override.
Uso: python3 jogo_dos_testes.py [--de _prova-iwd2ui] [--aplicar]      sem --aplicar so diz o que faria; nunca escreve por cima
A origem tem de estar SEM os consertos daqui (cenas_sem_brecha, passagem_so_com_a_equipe) e com o 1780. Desfazer: apagar a pasta.
"""
import argparse
import subprocess
import sys
from pathlib import Path

JOGOS = Path.home() / "Jogos"
LIMPO = JOGOS / "_teste-limpo"
PARTES = ("chitin.key", "WeiDU.log", "data", "lang", "override")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--de", default="_prova-iwd2ui")
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    de = JOGOS / a.de
    if falta := [p for p in PARTES if not (de / p).exists()]:
        sys.exit(f"{de} nao tem {falta}")
    log = (de / "WeiDU.log").read_text(encoding="utf-8", errors="replace")
    if "#1780 " not in log or "#1940 " in log:
        sys.exit(f"{de.name} nao serve: tem de ter o 1780 e nao ter o 1940")
    if LIMPO.exists():
        sys.exit(f"{LIMPO} ja existe")
    print(f"{'copiar' if a.aplicar else 'simulacao: copiaria'} {de} -> {LIMPO}: {', '.join(PARTES)}")
    if a.aplicar:
        LIMPO.mkdir()
        subprocess.run(["cp", "-a", "--reflink=always", *(str(de / p) for p in PARTES), str(LIMPO)], check=True)


if __name__ == "__main__":
    main()
