#!/usr/bin/env python3
"""sem_caixa.py - roda um programa de prova achando arquivo sem ligar para maiuscula e minuscula, como o jogo faz (pc-linux, 27/12/2026)

Na congelada o OBBLADE.chr virou OBBLADE.CHR (o WeiDU regravou o nome) e a provar_equipe.py parou; o jogo o lista normalmente. Nada e escrito nem renomeado.
Uso: python3 sem_caixa.py PROGRAMA.py [argumentos dele]
"""
import runpy
import sys
from pathlib import Path

_ler = Path.read_bytes


def ler(self):
    try:
        return _ler(self)
    except FileNotFoundError:
        outro = next((x for x in self.parent.iterdir() if x.name.lower() == self.name.lower()), None) if self.parent.is_dir() else None
        if outro is None:
            raise
        return _ler(outro)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    Path.read_bytes = ler
    sys.argv = sys.argv[1:]
    sys.path[0] = str(Path(sys.argv[0]).resolve().parent)
    runpy.run_path(sys.argv[0], run_name="__main__")
