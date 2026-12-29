#!/usr/bin/env python3
"""provar_matador_trono.py - P223, numa COPIA com o 2140: jogo NOVO no Trono de Bhaal tem a Mudanca para Matador, jogando direto e carregando cada save que o jogo grava sozinho.

As partidas sao as do provar_save_inicial.py (campanha tob); aqui so se le o poder na ficha do protagonista. Um uso so: dois reprovam.
Uso: python3 ferramentas/provar_matador_trono.py COPIA DESTINO [--so-comparar]   (~5 min)   Saida 0 = em todas; 1 = faltou ou sobrou; 2 = sem prova
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_bhaal as b  # noqa: E402
import provar_save_inicial as s  # noqa: E402


def comparar(lidos):
    """lidos = {partida: poderes no save de referencia, ou None se ela nao acabou}"""
    if len(lidos) < 2 or None in lidos.values():
        return 2, [f"sem prova: {n}" for n, x in lidos.items() if x is None] or ["sem prova: nenhum save sozinho para carregar"]
    ruim = [f"{n}: {x or 'sem a Mudanca para Matador'}" for n, x in lidos.items() if x != ["SPIN822"]]
    return int(bool(ruim)), ruim or [f"a Mudanca para Matador, um uso, nas {len(lidos)} partidas"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        s.campanha(a.copia, a.destino, "tob")
    d = a.destino / "tob"
    refs = {"novo": s.rapido(d / "novo/save"), **{x.name: s.rapido(d / x.name[:9] / "save") for x in s.sozinhos(d / "novo/comeco")}}
    saida, linhas = comparar({n: g and b.do_save(g.parent)[0] for n, g in refs.items()})
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
