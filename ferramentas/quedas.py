#!/usr/bin/env python3
"""quedas.py - P82: compila a biblioteca que impede quedas do proprio motor (quedas/quedas.c). O lancador a poe em todo jogo cujo executavel ela conhece.

Uso: python3 ferramentas/quedas.py compilar [DESTINO.so]     (padrao ~/.cache/eet-convidados/quedas.so; so recompila se o .c mudou)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402

FONTE = Path(__file__).resolve().parent / "quedas" / "quedas.c"
SO = convidados.SO.with_name("quedas.so")


def compilar(destino=SO):
    return convidados.compilar(destino, FONTE)


if __name__ == "__main__":
    if sys.argv[1:2] != ["compilar"] or len(sys.argv) > 3:
        raise SystemExit(__doc__)
    so = compilar(*sys.argv[2:])
    print(so or "sem gcc")
    sys.exit(so is None)
