#!/usr/bin/env python3
"""conferir_p26.py - P26 do univo-core: a Porta Dimensional está no jogo e os pares de feitiços parecidos continuam se aprendendo (28/12/2026; só lê, ~20 s)

Uso: python3 conferir_p26.py JOGO
Saída 0 = spwi402 fora da HIDESPL.2DA, na lista do mago, com pergaminho em loja, e os dois feitiços de cada par se aprendem; 1 = não
"""
import argparse
import sys
from pathlib import Path

import feiticos_iguais as f

# tabela "Mesmo efeito, com outra medida, na mesma lista" do FEITICOS-IGUAIS-E-ESCONDIDOS.md que o Rafael leu (0130752f4, 25/12); o documento é refeito a cada montagem, o pedido não
PARES = [
    ("sppr107", "sppr408"), ("sppr311", "sppr709"), ("sppr416", "sppr706"), ("sppr710", "sppr715"),
    ("sppr718", "sppr733"), ("spwi106", "spwi228"), ("spwi106", "spwi815"), ("spwi125", "spwi205"),
    ("spwi125", "spwi428"), ("spwi125", "spwi811"), ("spwi205", "spwi428"), ("spwi205", "spwi811"),
    ("spwi206", "spwi307"), ("spwi228", "spwi815"), ("spwi302", "spwi326"), ("spwi405", "spwi505"),
    ("spwi405", "spwi721"), ("spwi419", "spwi705"), ("spwi428", "spwi811"), ("spwi505", "spwi721"),
    ("spwi817", "spwi912"),
]


def julgar(pares, tem, esconde, lojas_de):
    """tem = {1: mago, 2: sacerdote}; lojas_de(n) = lojas que vendem o pergaminho"""
    aprende = (tem[1] | tem[2]) - esconde
    ruim = []
    if "spwi402" in esconde:
        ruim.append("spwi402 ainda está na HIDESPL.2DA")
    if "spwi402" not in tem[1]:
        ruim.append("spwi402 não está na lista do mago")
    if not lojas_de("spwi402"):
        ruim.append("nenhuma loja vende o pergaminho da spwi402")
    ruim += [f"não se aprende: {n} (par {a} e {b})" for a, b in pares for n in (a, b) if n not in aprende]
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    a = ap.parse_args(argv)
    l, _m, tem, esconde, _lojas, onde = f.carregar(a.jogo)
    p = f.pergaminhos(l)
    lojas = lambda n: sorted({o[4:] for i in p[n] for o in onde.get(i, []) if o.startswith("sto:")})  # noqa: E731
    ruim = julgar(PARES, tem, esconde, lojas)
    print(f"{len(PARES)} pares; Porta Dimensional em {len(lojas('spwi402'))} loja(s): {', '.join(lojas('spwi402')[:6])}")
    print(*ruim, sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
