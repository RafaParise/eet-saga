#!/usr/bin/env python3
"""contagem_exata.py - missao que exige um numero EXATO de mortes: ha inimigos na conta certa? (P82; univo-core, 26/12/2026). So leitura.

Uma variavel que o roteiro da criatura aumenta ao morrer, e que uma conversa compara com igual (Global(...,20)), trava se houver inimigo a menos, ou se a pessoa matar um a mais antes de voltar.
Conta os bichos que JA nascem no mapa, por area; os que um roteiro cria nao entram. Area aonde ninguem chega nao conta (areas_ligadas.py).
Uso: python3 contagem_exata.py JOGO     ~15 s.  Saida 0 = todas fecham; 1 = alguma nao fecha; 2 = nao achou nenhuma
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

import areas_ligadas
import corrente_capitulos

ROTEIROS = (0x248, 0x250, 0x258, 0x260, 0x268)


def aumenta(bcs):
    """variaveis globais que o roteiro compilado soma (acao 109, IncrementGlobal)"""
    out = set()
    for a in re.finditer(rb"(?s)AC\s*109OB(.*?)AC", bcs):
        out |= {z.decode("latin1").lower() for z in re.findall(rb'(?i)"GLOBAL([^"\r\n]+)"', a[1])[:1]}
    return out


def pedidas(dlg):
    """{(variavel, numero)} comparadas com igual, de 2 em diante, em quem tambem diz 'ainda faltam' (GlobalLT) ou soma 1 ao pagar"""
    x = dlg.decode("latin1").lower()
    paga = set(re.findall(r'incrementglobal\("([^"]+)","global",1\)', x)) | {v for v, _ in re.findall(r'globallt\("([^"]+)","global",(\d+)\)', x)}
    return {(v, int(k)) for v, k in re.findall(r'(?<![!\w])global\("([^"]+)","global",(\d+)\)', x) if int(k) > 1 and v in paga
            and f'globalgt("{v}","global",{int(k) - 1})' not in x}  # "maior que 8" ao lado do 9 ja aceita matar a mais


def fecha(quer, ha):
    """quer = numeros pedidos; ha = quantos nascem. O numero seguinte ao certo costuma ser a marca de premio pago"""
    return ha in quer


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    s = corrente_capitulos.Saga(a.parse_args(argv).jogo.resolve())
    t = areas_ligadas.txt
    soma = {n: z for n, d in s.d["bcs"].items() if (z := aumenta(d))}
    de = collections.defaultdict(set)  # variavel -> criaturas que a somam
    for n, d in s.d["cre"].items():
        if d[:4] == b"CRE ":
            for o in ROTEIROS:
                for v in soma.get(t(d[o:o + 8]), ()):
                    de[v].add(n)
    ares = {n: d for n, d in s.d["are"].items() if d[:4] == b"AREA"}
    entra = {p for d in ares.values() for _, p, _, _ in areas_ligadas.saidas(d)} | {z.decode() for e in ("bcs", "dlg") for d in s.baixo[e].values() for z in re.findall(rb'"([a-z]{2}\d{4}\w?)"', d)}
    onde = collections.defaultdict(collections.Counter)
    for n, d in ares.items():
        o, = struct.unpack_from("<I", d, 0x54)
        for i in range(struct.unpack_from("<H", d, 0x58)[0]):
            onde[t(d[o + 272 * i + 0x80:o + 272 * i + 0x88])][n] += 1
    pede = collections.defaultdict(lambda: (set(), set()))
    for n, d in s.d["dlg"].items():
        for v, k in pedidas(d):
            if v in de:
                pede[v][0].add(k)
                pede[v][1].add(n)
    ruins = vistas = 0
    for v, (quer, quem) in sorted(pede.items()):
        areas = collections.Counter()
        for c in de[v]:
            areas.update(onde[c])
        if not areas:
            continue  # conversa de romance e afins: ninguem nasce no mapa com esta conta
        vistas += 1
        vale = {n: q for n, q in areas.items() if n in entra}
        ok = fecha(quer, sum(vale.values()))
        ruins += not ok
        print(f"{'ok' if ok else 'OLHAR':6} {v}: {', '.join(sorted(quem))} pede {sorted(quer)}; nascem {sum(vale.values())} em {dict(vale)}" + (f"; fora do alcance {({n: q for n, q in areas.items() if n not in entra})}" if len(vale) < len(areas) else ""))
    print(f"{vistas} contagens, {ruins} para olhar")
    return 2 if not vistas else int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
