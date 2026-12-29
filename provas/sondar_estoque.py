#!/usr/bin/env python3
"""sondar_estoque.py - P289: que estoque o motor da a um item com cargas posto a venda por AddStoreItem(loja, item, A, B), em partida (univo-core, 29/12/2026)
Cada combinacao de A e B vai numa loja diferente, com os mesmos itens (cargas do 1o poder N: 2, 3, 5, 16 e 25, e um sem cargas), numa partida so; le o estoque e a carga no save, sem abrir loja.
Uso: ~/.cache/eet-vaga.sh python3 sondar_estoque.py COPIA DESTINO [--so-comparar]      ~2 min
Saida 0 = lido; 2 = sem prova
"""
import struct
import sys
from pathlib import Path

import provar_itens_do_norte as P

ITENS = {"uvj389": 2, "uvj044": 3, "uvj024": 5, "uvj110": 16, "uvj716": 25, "uvj001": 1}
COMBINA = {"taerum": ("1", "1"), "ulgoth": ("1", "N"), "highhedg": ("N", "1"), "ribald": ("N", "N")}


def acoes():
    return [f'AddStoreItem("{loja}","{i}",{n if a == "N" else 1},{n if b == "N" else 1})' for loja, (a, b) in COMBINA.items() for i, n in ITENS.items()]


def ler(save):
    """{loja: {item: (estoque, cargas)}}"""
    sav = next(p for p in Path(save).iterdir() if p.name.lower() == "baldur.sav").read_bytes()
    out = {}
    for nome, b in P.li.areas(sav).items():
        if nome.endswith(".sto") and nome[:-4] in COMBINA:
            o, n = struct.unpack_from("<II", b, 0x34)
            linhas = {b[o + 28 * k:o + 28 * k + 8].split(b"\0")[0].decode("latin-1").lower(): (struct.unpack_from("<I", b, o + 28 * k + 20)[0], struct.unpack_from("<3H", b, o + 28 * k + 10)) for k in range(n)}
            out[nome[:-4]] = {i: linhas.get(i) for i in ITENS}
    return out


def main(argv):
    copia, destino = Path(argv[0]), Path(argv[1])
    if "--so-comparar" not in argv:
        fs = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"), *((400, P.E(x)) for x in acoes()), (8000, P.E("SaveGame(1)") + " uvLog('salvou1.')"), (1000, "uvLog('fim.')")]
        P.jogar(copia, destino, fs)
    s = P.v.ultimo(destino / "partida/salvou1")
    tem = ler(s) if s else {}
    if set(tem) != set(COMBINA) or any(x is None for q in tem.values() for x in q.values()):
        print("SEM PROVA:", tem or "a partida nao salvou")
        return 2
    for loja, (a, b) in COMBINA.items():
        print(f"AddStoreItem(loja,item,{a},{b}):", "; ".join(f"N={ITENS[i]} estoque {e} cargas {c}" for i, (e, c) in tem[loja].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
