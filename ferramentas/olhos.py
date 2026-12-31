#!/usr/bin/env python3
"""olhos.py - P369: compila a biblioteca que da a cor dos olhos acesos dos seis (olhos/olhos.c). O lancador a poe no jogo que tem o componente 2700. Os desenhos sao do olhos_dos_seis.py.

Uso: python3 ferramentas/olhos.py compilar [DESTINO.so]     (padrao ~/.cache/eet-convidados/olhos.so; so recompila se o .c mudou)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402

FONTE = Path(__file__).resolve().parent / "olhos" / "olhos.c"
SO = convidados.SO.with_name("olhos.so")
MARCA = "60f1.ini"  # com ela no override o lancador liga a biblioteca


def compilar(destino=SO):
    return convidados.compilar(destino, FONTE)


if __name__ == "__main__":
    if sys.argv[1:2] != ["compilar"] or len(sys.argv) > 3:
        raise SystemExit(__doc__)
    so = compilar(*map(Path, sys.argv[2:]))
    print(so or "sem gcc")
    sys.exit(so is None)
