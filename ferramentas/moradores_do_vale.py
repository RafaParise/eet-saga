#!/usr/bin/env python3
"""moradores_do_vale.py - P333, componente 2210: os moradores do Icewind Dale que o jogo original protege (classe INNOCENT) estao protegidos na saga? (so le; 29/12/2026)

A lista e a do proprio componente (mods/univo_eet/lib/moradores_do_vale.tph). Com --original, confere tambem que ela e a do jogo comprado, inteira.
Uso: python3 moradores_do_vale.py JOGO [--original PASTA_DO_ICEWIND_DALE]        saida 0 = todos INNOCENT; 1 = falta
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lojas_itens import Leitor  # noqa: E402

TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/moradores_do_vale.tph"
INOCENTE = 155
HOMONIMO = {"quinn"}  # o Quinn do BG1, ja INNOCENT; o do Icewind Dale nao veio com esse nome


def lista():
    return re.search(r"ACTION_FOR_EACH uv_c IN(.*?)BEGIN", TPH.read_text(encoding="utf-8"), re.S)[1].split()


def classe(l, n):
    d = l.ler(n, "cre")
    return d[0x273] if d[:8] == b"CRE V1.0" else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--original", type=Path)
    a = ap.parse_args(argv)
    l, nomes = Leitor(a.jogo), lista()
    ruins = [n for n in nomes if classe(l, n) != INOCENTE]
    print(f"{len(nomes)} moradores; sem a classe INNOCENT: {len(ruins)} {ruins[:8]}")
    if a.original:
        o, tem = Leitor(a.original), set(l.nomes("cre"))
        dele = {n for n in o.nomes("cre") if classe(o, n) == INOCENTE and n in tem} - HOMONIMO
        ruins += sorted(dele ^ set(nomes))
        print(f"INNOCENT no original com ficha na saga: {len(dele)}; diferenca da lista: {sorted(dele ^ set(nomes))[:8]}")
    return 1 if ruins else 0


if __name__ == "__main__":
    sys.exit(main())
