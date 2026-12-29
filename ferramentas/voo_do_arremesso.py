#!/usr/bin/env python3
"""voo_do_arremesso.py - P345, componente 2370: toda arma jogada voa na velocidade da tabela, e nenhuma passa da flecha (so le).

Uso: python3 ferramentas/voo_do_arremesso.py JOGO [--lista]     saida 0 = todas certas; 1 = ha lenta ou rapida demais; 2 = nada lido
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from desenhos_do_iwd import campo, ler, numeros, texto  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

VOA = {16: ("adaga", 55), 24: ("dardo", 55), 29: ("azagaia", 55), 21: ("martelo", 50), 25: ("machado", 50)}
FLECHA = 60


def arremessos(l):
    """[(item, tipo, projetil, velocidade, figura no ar)] de toda arma jogada; o cuspe de criatura fica fora"""
    na, out = numeros(l), []
    for n in sorted(l.nomes("itm")):
        d = l.ler(n, "itm")
        if len(d) < 0x72 or (t := campo(d, "<H", 0x1C)) not in VOA:
            continue
        for x in {na.get(campo(h, "<H", 0x2A) - 1, "") for h in ler(d, 56)[1] if h[0] == 2 and campo(h, "<H", 0x2A) > 1}:
            p = l.ler(x, "pro") if x else b""
            if len(p) >= 0x200 and campo(p, "<H", 8) == 2 and texto(p, 0x104) != "acidblob":
                out.append((n, t, x, campo(p, "<H", 0xA), texto(p, 0x104)))
    return out


def main(argv):
    todos = arremessos(Leitor(argv[1]))
    ruim = [f"{n}: {VOA[t][0]} voa a {v} ({x})" for n, t, x, v, _ in todos if not VOA[t][1] <= v <= FLECHA]
    if "--lista" in argv:
        print(*(f"{VOA[t][0]}\t{n}\t{x}\t{v}\t{f}" for n, t, x, v, f in todos), sep="\n")
    print(*ruim[:40], sep="\n")
    print(f"{len(todos)} armas jogadas, {len(ruim)} fora da tabela")
    return 2 if not todos else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
