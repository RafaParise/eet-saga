#!/usr/bin/env python3
"""cursor_iwd2.py - P106 da EET: tira o CURSORS.BAM do IWD2 comprado para o remendo cursor_iwd2.tph (arte comprada: a pasta fica fora do git).
Só entrega se servir no lugar do da saga: 48 ciclos de um quadro, ponto do clique dentro do desenho.
Uso, de qualquer pasta: python3 cursor_iwd2.py PASTA_DO_MOD/cursor     Saída 0 = entregue; 1 = não serve; 2 = uso errado"""
import os
import sys
from pathlib import Path

from estocada_antiga import Bam  # põe a pasta ferramentas da EET no caminho

EET = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)"


def serve(d):
    """"" se serve; senão, o que está errado"""
    b = Bam(d)
    if [len(c) for c in b.ciclos] != [1] * 48:
        return f"{len(b.ciclos)} ciclos, e o motor quer 48 de um quadro"
    fora = [k for k, (c,) in enumerate(b.ciclos) if c >= len(b.quadros) or not (0 <= b.quadros[c][1] < b.quadros[c][0].shape[1] and 0 <= b.quadros[c][2] < b.quadros[c][0].shape[0])]
    return f"ponto do clique fora do desenho: {fora}" if fora else ""


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    saida = Path(sys.argv[1]).resolve()
    os.chdir(EET)  # telas_iwd2 acha o jogo a partir daqui
    import telas_iwd2
    d = telas_iwd2.Jogo().ler("CURSORS", "BAM")
    if ruim := serve(d):
        print(ruim)
        return 1
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "CURSORS.BAM").write_bytes(d)
    print(f"{saida}/CURSORS.BAM: 48 cursores")
    return 0


if __name__ == "__main__":
    sys.exit(main())
