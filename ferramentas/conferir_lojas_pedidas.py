#!/usr/bin/env python3
"""Toda loja pedida por StartStore em dialogo (DLG) ou roteiro (BCS) existe? O motor CAI quando nao (CStore::SetResRef, 24/12/2026).

conferir_lojas_pedidas.py JOGO     0 = todas existem
"""
import re
import sys
from pathlib import Path

from lojas_itens import Leitor

DESLIGADAS = {"00BASHS2", "00BASHS3"}  # Bashshar: o iwd2_eet pos as duas respostas atras de False(); ninguem chega nelas
NO_DLG = re.compile(rb'StartStore\(\s*"([^"]*)"', re.I)
NO_BCS = re.compile(rb'AC\r?\n150OB[^"]*"([^"]*)"')  # acao 150 do ACTION.IDS; o primeiro texto e a loja


def pedidas(dados, ext):
    return {x.decode("latin1").upper()[:8] for x in (NO_DLG if ext == "dlg" else NO_BCS).findall(dados)}


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    l = Leitor(Path(sys.argv[1]))
    quem, n = {}, 0
    for ext in ("dlg", "bcs"):
        for nome in l.nomes(ext):
            n += 1
            for x in pedidas(l.ler(nome, ext) or b"", ext):
                quem.setdefault(x, set()).add(f"{nome}.{ext}")
    tem = {x.upper() for x in l.nomes("sto")}
    falta = sorted(set(quem) - tem - DESLIGADAS)
    for x in falta:
        print(f"{x or '(vazio)'}: {', '.join(sorted(quem[x])[:6])}")
    print(f"{n} dialogos e roteiros, {len(quem)} lojas pedidas, {len(falta)} que nao existem")
    return 1 if falta or not quem else 0


if __name__ == "__main__":
    sys.exit(main())
