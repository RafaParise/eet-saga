#!/usr/bin/env python3
"""provar_bandos_equilibrados.py - P239, em partida, numa CÓPIA: os pontos do 2620 soltam bandos variados, um por vez e no tamanho da conta? (parise-linux, 30/12/2026)

É o provar_bandos.py da EET, com uma conta a mais: o grupo do próprio BG2 (Difficulty acima de 1, sem o bit 0x80) nasce INTEIRO, não é cortado pela verba (docs/ENCONTROS-FORMULA.md).
Uso: python3 provar_bandos_equilibrados.py COPIA DESTINO --montado PASTA --areas BG5201,BG2100 --casos 6n5      PASTA = saída do bandos_equilibrados.py montar
Saída igual à do provar_bandos.py: 0 certo, 1 errado, 2 sem prova. ~9 min por área e caso.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.environ.get("EET_FERRAMENTAS") or str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))


def inteiro(conta):
    return lambda dif, poderes, verba: len(poderes) if dif > 1 else conta(dif, poderes, verba)


if __name__ == "__main__":
    import provar_bandos as b
    b.quantos = inteiro(b.quantos)
    b.e.XP.setdefault(8, 125000)  # guerreiro de nível 8: seis somam 48, o começo do BG2
    b.e.XP.setdefault(12, 1000000)  # nível 12: seis somam 72, a maior soma em que a AR5202 dá 1,96 vez a experiência
    sys.exit(b.main())
