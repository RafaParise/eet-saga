#!/usr/bin/env python3
"""gerar_flecha.py - P105 e P117: os arcos com a flecha na corda, numa pasta, para o componente 1070 do univo_eet (fim da pilha: refazer a aparencia inteira custa ~30 min).

O desenho e o flechas() do gerar_aparencias.py. Le o arco de FABRICA (o do .bif), nao o que ja esta na override: la pode haver a flecha antiga, de 1 ponto.
Uso: python3 gerar_flecha.py JOGO SAIDA        Saida 0 = gerou (os 12 dos corpos antigos e os dos novos: 52, ou 64 com a pixie, o homem-lagarto e o minotauro)
"""
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_aparencias as g  # noqa: E402


def main(argv=None):
    a = argv or sys.argv[1:]
    if len(a) != 2:
        print(__doc__)
        return 2
    f, saida = g.Fonte(Path(a[0])), Path(a[1])
    for n in [n for n in f.k.ov if re.fullmatch(r"W[QP].B[WS]SAE?\.BAM", n.upper())]:
        if (n.upper()[:-4], g.BAM) in f.k.r:
            del f.k.ov[n]
    arcos = g.flechas(f)
    shutil.rmtree(saida, ignore_errors=True)
    saida.mkdir(parents=True)
    for n, b in arcos.items():
        (saida / n).write_bytes(b)
    print(f"{len(arcos)} arcos em {saida}")
    return int(len(arcos) not in (64, 76))


if __name__ == "__main__":
    sys.exit(main())
