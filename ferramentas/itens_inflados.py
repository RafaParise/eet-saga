#!/usr/bin/env python3
"""itens_inflados.py - P341, componente 2610: as Faixas de Foco, o Amuleto de Barreiras, a Armadura de Placa Sarevok, o Escudo Torre +3, o Escudo Argent +2 e a Grande Unidade de Metal, em toda copia, dao e dizem o numero da fonte (so le).
Uso: python3 ferramentas/itens_inflados.py JOGO     saida 0 = certo; 1 = ha diferenca
"""
import sys

from equilibrio_de_itens import ao_vestir, descricao, nome
from lojas_itens import Leitor

QUER = {"z0brachf": ({86: 5, 87: 5, 88: 5, 89: 5}, "- Resistência a corte, esmagamento, perfuração e projétil: +5%"), "fcaml01": ({166: 20}, "- Resistência à Magia: +20%"),
        "c#stsrva": ({166: 10}, "- Resistência à Magia: +10%"),
        "ushld3b": ({86: 5, 87: 5, 88: 5}, "- Resistência a Corte: +5%\n- Resistência a Esmagamento: +5%\n- Resistência à Perfuração: +5%\n- Resistência ao Fogo: +15%"),
        "argent": ({166: 10}, "Resistência à Magia: +10%"), "secret05": ({0: -4}, "Classe de Armadura: -4 (-8 contra corte, -7 contra perfuração e projétil)")}


def faltas(l):
    de = {nome(l.ler(b, "itm")): b for b in QUER}
    for n in l.nomes("itm"):
        d = l.ler(n, "itm") or b""
        if len(d) > 0x71 and nome(d) in de:
            quer, diz = QUER[de[nome(d)]]
            da = {x[0]: x[1] for x in ao_vestir(d) if x[0] in quer and (x[0] or x[2] == 16)}  # do efeito 0, so a CA de base
            if da != quer:
                yield f"{n}: da {da}, devia {quer}"
            if diz not in descricao(l, n):
                yield f"{n}: o texto nao diz {diz!r}"


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        raise SystemExit(__doc__)
    f = list(faltas(Leitor(sys.argv[1])))
    print("\n".join(f) or "certo: os seis itens dao o numero da fonte e o texto diz")
    sys.exit(bool(f))
