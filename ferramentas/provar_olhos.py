#!/usr/bin/env python3
"""provar_olhos.py - P369, em partida: cria os seis clicando e fotografa a mochila de cada um e a equipe no mapa, de noite e de dia, duas vezes ao mesmo tempo: com a olhos.so e sem ela.

Uso: python3 ferramentas/provar_olhos.py COPIA DESTINO [--so-contar]     ~4 min, duas partidas (cada uma pede a sua vaga)
A tela suaviza a figura, e a cor exata nao chega a foto: vale a diferenca entre as duas. Saida 0 = no rosto de cada um os pontos dos olhos foram para a cor da biografia, e nada mais mudou
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import olhos  # noqa: E402
import olhos_dos_seis as o  # noqa: E402
import provar_biografia_na_tela as t  # noqa: E402

BARRA = [(792 + 58 * k, 553) for k in range(6)]  # os retratos, em 1280x720
ROSTO = (590, 110, 710, 260)


def passos():
    p = t.passos("bg1")
    p = p[:p.index("foto:jogo")]
    p += "console:1 espera:1.5 tecla:Escape espera:2.5 foto:noite console:2 espera:1.5 tecla:Escape espera:2.5 foto:dia tecla:i espera:2".split()
    for k, (x, y) in enumerate(BARRA, 1):
        p += [f"clique:{x},{y}", "espera:0.8", f"foto:rosto{k}"]
    return p


def acesos(com, sem, cor):
    """(pontos que foram para a cor dos olhos, outros que mudaram) no rosto"""
    a, b = (np.asarray(Image.open(x).convert("RGB").crop(ROSTO)).astype(int) for x in (com, sem))
    longe = lambda m: np.abs(m - np.array(cor)).sum(-1)  # noqa: E731
    mudou = np.abs(a - b).sum(-1) > 24
    foi = mudou & (longe(a) < longe(b))
    return int(foi.sum()), int((mudou & ~foi).sum())


def contar(destino):
    ruim = 0
    for k, x in enumerate(o.SEIS.values(), 1):
        foi, resto = acesos(*(destino / d / f"rosto{k}.png" for d in ("com", "sem")), x[6])
        print(f"{x[0]}: {foi} pontos acesos no rosto, {resto} mudaram para outra cor")
        ruim += foi < 4 or resto > 0
    print(f"{ruim} de 6 com falta; olhe tambem com/noite.png e com/dia.png")
    return int(ruim > 0)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-contar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_contar:
        p = []
        for lado in ("com", "sem"):
            amb = {k: v for k, v in os.environ.items() if k != "UVABRIU_SO"}
            if lado == "com":
                amb["UVABRIU_SO"] = str(olhos.compilar())
            p.append(subprocess.Popen([str(Path.home() / ".cache/eet-vaga.sh"), sys.executable, str(Path(__file__).with_name("foto_jogo.py")), str(a.copia), str(a.destino / lado),
                                       "--console", "C:Eval('DayNight(0)') C:Eval('MoveViewObject(Player3,INSTANT)')", "--console", "C:Eval('DayNight(12)')", *passos()], env=amb))
            if os.environ.get("EET_VAGA_DENTRO"):  # dentro de uma vaga cabe uma partida: uma depois da outra
                p[-1].wait()
        if any([x.wait() for x in p]):
            print("SEM PROVA: faltou foto")
            return 2
    return contar(a.destino)


if __name__ == "__main__":
    sys.exit(main())
