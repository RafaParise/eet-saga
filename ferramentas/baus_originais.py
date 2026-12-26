#!/usr/bin/env python3
"""baus_originais.py - P87: todo item que o jogo comprado põe num baú continua no baú dele. Só lê (26/12/2026).

  python3 ferramentas/baus_originais.py JOGO

Compara cada área do .bif com a que está valendo (override), baú por baú. Saída 0 = nada sumiu
sem motivo escrito em docs/baus-motivos.json. Limite: área que só existe no override (as do Baldur's Gate 1 trazidas pelo EET) não tem original aqui;
essas quem confere é o historia_intacta.py, pela guarda do WeiDU.
"""
import json
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from historia_intacta import Jogo  # noqa: E402

MOTIVOS = Path(__file__).resolve().parent.parent / "docs/baus-motivos.json"


def baus(b):
    """[(nome do baú, posição, [itens])] de um .are"""
    oc, nc, ni, oi = struct.unpack_from("<IHHI", b, 0x70)
    itens = [b[oi + 20 * k:oi + 20 * k + 8].split(b"\0")[0].decode("latin1").upper() for k in range(ni)]
    saida = []
    for k in range(nc):
        o = oc + 192 * k
        de, n = struct.unpack_from("<II", b, o + 0x40)
        saida.append((b[o:o + 32].split(b"\0")[0].decode("latin1"), struct.unpack_from("<HH", b, o + 32), [i for i in itens[de:de + n] if i]))
    return saida


def perdas(antes, depois):
    """[(item, quantos faltam, [baús originais])], baú por baú: item que foi parar noutro baú também conta, e precisa de motivo.
    O mesmo baú é o da mesma ordem e nome (mod que acerta o clique muda o lugar: AR0205); se a ordem mudou, o do mesmo lugar no mapa."""
    d = baus(depois)
    faltam = defaultdict(list)
    for k, (nome, onde, itens) in enumerate(baus(antes)):
        mesmo = d[k] if k < len(d) and d[k][0] == nome else next((x for x in d if x[1] == onde), ("", onde, []))
        for item, n in (Counter(itens) - Counter(mesmo[2])).items():
            faltam[item] += [nome] * n
    return [(i, len(b), b) for i, b in sorted(faltam.items())]


def main():
    j = Jogo(sys.argv[1])
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8"))
    areas = ruins = 0
    vistos = set()
    for nome in j.nomes("ARE"):
        if nome not in j.solto or nome not in j.chave:
            continue
        antes = j.do_bif(nome)
        if not antes:
            continue
        areas += 1
        for item, n, onde in perdas(antes, j.solto[nome].read_bytes()):
            chave = f"{nome[:-4]} {item}"
            if chave in motivos:
                vistos.add(chave)
                continue
            ruins += 1
            print(f"SUMIU {chave} x{n}, de {', '.join(onde)}")
    sobra = set(motivos) - vistos - {"_leia"}
    if sobra:
        print("motivo sem uso (o item voltou ou a área mudou):", ", ".join(sorted(sobra)))
    print(f"{areas} áreas originais mexidas por mod; {ruins} item(ns) sumido(s) sem motivo; {len(vistos)} com motivo")
    return 1 if ruins or not areas else 0


if __name__ == "__main__":
    sys.exit(main())
