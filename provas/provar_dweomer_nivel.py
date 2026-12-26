#!/usr/bin/env python3
"""provar_dweomer_nivel.py - P205, numa COPIA: com o surto forcado pelo efeito do Dweomer Descuidado de Nahal (280), o nivel do mago entra na rolagem, como o texto diz? (pc-linux, 26/12/2026)

Mesma medida do provar_escudo_caos.py, com outros grupos: nivel 1 e 20, com e sem o kit de mago desvairado, e o de nivel 20 com o Escudo do Caos. Se o nivel entra, linha ate 20 nao sai.
Medido: so entra para quem tem o kit; o mago comum de nivel 20 tira linha a partir da 1. E o que o texto diz ("o nivel do mago desvairado").
Uso: python3 provar_dweomer_nivel.py COPIA DESTINO [--so-comparar]      1 partida, ~1 min.
Saida 0 = entra para o desvairado e so para ele; 1 = diferente; 2 = falta prova.
"""
import sys

import provar_escudo_caos as e

DESVAIRADO = 0x8000  # KIT.IDS 0x80000000, com as metades trocadas, como a ficha grava
GRUPOS = [("nivel 1, mago comum", (), 0, (1, 0)), ("nivel 20, mago comum", (), 0, (20, 0)), ("nivel 1, desvairado", (), 1, (1, DESVAIRADO)), ("nivel 20, desvairado", (), 20, (20, DESVAIRADO)),
          ("nivel 20, desvairado com o Escudo do Caos", (e.MENOR,), 35, (20, DESVAIRADO))]


MINIMO = 30  # aqui o bonus e de 20 ou mais: 30 rolagens sem nenhuma embaixo, por acaso, e 1 em 800
PERTO = 12


def prepara():
    """troca os grupos da outra prova; o SURGEMOD continua so com o escudo, e a coluna do esperado soma o nivel"""
    e.GRUPOS = [z[:3] for z in GRUPOS]
    e.FICHA = {i: z[3] for i, z in enumerate(GRUPOS)}
    e.PRAZOS = []


def julgar(lido):
    rola = lido[0]
    out = []
    for g, (nome, _, vale, _) in enumerate(GRUPOS):
        r = [z for i in range(g * e.POR_GRUPO, (g + 1) * e.POR_GRUPO) for z in rola.get(i, [])]
        out.append((None if not MINIMO <= len(r) <= e.POR_GRUPO * e.RODADAS * 1.1 else min(r) > vale and any(z <= vale + PERTO for z in r), f"{nome}: {len(r)} rolagens, da linha {min(r, default=None)} a {max(r, default=None)}; esperado a partir de {vale + 1}"))
    return out


if __name__ == "__main__":
    prepara()
    e.julgar = julgar
    sys.exit(e.main([*sys.argv[1:], "--parte", "rola"]))
