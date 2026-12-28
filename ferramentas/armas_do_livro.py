#!/usr/bin/env python3
"""armas_do_livro.py JOGO - P308 e P311: a lanca de duas maos com 1d8+1 e o arremesso a mao com o tipo de dano do livro, no arquivo e no texto (so le; ~5 s).

Saida 0 = 100% dos itens certos; 1 = ha item fora (lista). Os de EXCECAO tem o motivo. Conserto: componente 2070 (lib/armas_do_livro.tph). Fontes: docs/ARMAS-LIVROS.md
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

LIVRO = {16: (1, "perfuração"), 21: (2, "esmagamento"), 24: (1, "perfuração"), 25: (3, "corte"), 29: (1, "perfuração")}
EXCECAO = {"uvj664": "Nove Passos: 1d8 com +1 so no acerto, como no Icewind Dale 2", "z1spernp": "Nove Passos, a original do Icewind Dale 2"}
PROJETIL = re.compile(r"Tipo de [Dd]ano[^:\n]*: *[Pp]rojétil|Dano[^:\n]*: *\d[^(\n]*\(projétil\)")


def julgar(d, texto=""):
    """[defeitos] de um ITM"""
    if d[:4] != b"ITM " or len(d) < 0x72:
        return []
    cat, = struct.unpack_from("<H", d, 0x1C)
    if cat not in LIVRO:
        return []
    o, n = struct.unpack_from("<IH", d, 0x64)
    hs = [o + 0x38 * i for i in range(n)]
    mao = [h for h in hs if d[h] == 2 and d[h + 0x10] == 0]
    ruins = [f"arremesso com o tipo {t}" for h in mao if (t := struct.unpack_from("<H", d, h + 0x1C)[0]) == 4]
    if mao and PROJETIL.search(texto):
        ruins.append("o texto ainda diz projetil")
    if cat == 29 and not mao and d[0x31] == 98 and d[0x18] & 2:
        for h in hs:
            bonus, acerto = struct.unpack_from("<h", d, h + 0x1A)[0], struct.unpack_from("<h", d, h + 0x14)[0]
            if d[h] == 1 and d[h + 0x18] == 1 and (d[h + 0x16] < 8 or d[h + 0x16] == 8 and bonus < 1 or d[h + 0x16] == 8 and bonus == acerto):
                ruins.append(f"lanca com 1d{d[h + 0x16]}{bonus:+d}")
            m = ([None] + list(re.finditer(r"Dano: *(\d+)[dD](\d+)(?: *\+ *(\d+))?", texto)))[-1]  # o ultimo: o texto de nao identificado vem antes e descreve a lanca comum
            if m and d[h] == 1 and (int(m[1]), int(m[2]), int(m[3] or 0)) != (d[h + 0x18], d[h + 0x16], bonus):
                ruins.append(f"o texto diz {m[0]} e o golpe e {d[h + 0x18]}d{d[h + 0x16]}{bonus:+d}")
    return ruins


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        print(__doc__)
        return 2
    l, n, ruins = Leitor(sys.argv[1]), 0, []
    for i in l.nomes("itm"):
        d = l.ler(i, "itm")
        if len(d) < 0x72:
            continue
        n += 1
        t = "\n".join(l.txt(struct.unpack_from("<i", d, p)[0]) for p in (0x50, 0x54))
        ruins += [f"{i}: {r}" for r in julgar(d, t) if i not in EXCECAO]
    print("\n".join(ruins))
    print(f"{n} itens lidos, {len(ruins)} fora do livro, {len(EXCECAO)} excecoes escritas")
    return int(bool(ruins))


if __name__ == "__main__":
    raise SystemExit(main())
