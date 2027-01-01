#!/usr/bin/env python3
"""A ordem em que os saves rapidos foram gravados (01/01/2027). Modulo unico: as provas nao escolhem mais o save cada uma do seu jeito.

Nem o relogio do jogo nem o numero do nome servem sozinhos:
- o relogio (campo 8 do .gam) empata com o jogo pausado e ja recuou 1 ponto entre dois saves (leva 19, `-2` com 2111 e `-3` com 2110);
- o motor guarda 4 saves rapidos (X, X-2, X-3, X-4) e o 5o grava por cima do 1o com o mesmo nome: em 647 de 3.974 pastas o de numero maior nao e o mais novo.
Os quatro formam um anel. Na ordem do numero, a unica queda GRANDE do relogio e o ponto onde o anel recomeca: o que vem depois dela e o mais velho.
Sem prova possivel: 5 saves no mesmo instante (jogo pausado o tempo todo): o anel nao tem queda e sai a ordem do numero.
"""
import re
import struct
from pathlib import Path

FOLGA = 2  # pontos do relogio (segundos de jogo) que ainda contam como empate; o recuo visto foi de 1


def gam_de(pasta):
    return next(p for p in Path(pasta).iterdir() if p.name.lower() == "baldur.gam")


def relogio(pasta):
    with gam_de(pasta).open("rb") as h:
        return struct.unpack_from("<I", h.read(12), 8)[0]


def numero(pasta):
    """`000000001-X` = 1, `000000001-X-2` = 2"""
    m = re.search(r"-(\d+)$", Path(pasta).name)
    return int(m[1]) if m else 1


def anel(itens):
    """itens = [(numero, relogio, coisa)] de UM personagem; devolve as coisas da mais velha para a mais nova"""
    v = sorted(itens, key=lambda x: x[0])
    quedas = [i for i, (a, b) in enumerate(zip(v, v[1:]), 1) if a[1] - b[1] > FOLGA]
    if len(quedas) == 1 and v[-1][1] <= v[0][1] + FOLGA:
        v = v[quedas[0]:] + v[:quedas[0]]
    elif quedas:  # carregou save antigo no meio: nao e um anel so, resta o relogio
        v.sort(key=lambda x: (x[1], x[0]))
    return [x[2] for x in v]


def em_ordem(pastas):
    """as pastas de save da mais velha para a mais nova. A partida de origem (nome que nao e save rapido) vem antes; dois personagens: cada um no seu anel, pelo relogio do mais novo"""
    fora, aneis = [], {}
    for p in map(Path, pastas):
        if not p.name.startswith("000000001-"):
            fora.append((relogio(p), p.name, p))
        else:
            aneis.setdefault((str(p.parent), re.sub(r"-\d+$", "", p.name)), []).append((numero(p), relogio(p), p))
    grupos = sorted((anel(x) for x in aneis.values()), key=lambda g: relogio(g[-1]))
    return [p for *_, p in sorted(fora)] + [p for g in grupos for p in g]


def mais_novo(pastas):
    return (em_ordem(pastas) or [None])[-1]


def da_partida(pasta, passos="s*"):
    """os saves rapidos de uma partida, cada um uma vez, na ordem. Cada passo (s0, s1... s10) copiou a pasta de saves inteira: o mesmo save aparece em varios, e se reconhece pelo conteudo, nao pelo relogio"""
    copias = [g for s in Path(pasta).glob(passos) if (g := em_ordem(s.glob("000000001-*")))]
    vistos, out = set(), []
    for g in sorted(copias, key=lambda g: (relogio(g[-1]), [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", g[0].parent.name)])):  # s1 pode ser a copia do meio e s0 a do fim
        for p in g:
            b = gam_de(p).read_bytes()
            if b not in vistos:
                vistos.add(b)
                out.append(p)
    return out
