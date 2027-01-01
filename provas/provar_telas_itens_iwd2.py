#!/usr/bin/env python3
"""provar_telas_itens_iwd2.py - 2590, numa COPIA: a janela do item mostra em jogo a historia nova dos itens do Icewind Dale 2? (pc-linux, 31/12/2026)

Escolhe sozinho, entre os itens cuja descricao o 2590 trocou, o de texto mais comprido e o maior de cada tipo; entrega ao heroi, abre a janela de cada um, le o que o motor entrega e fotografa.
O item entra ja identificado: so nesta prova, o saber pedido vai a 0 e o arquivo volta ao que era no fim.
Uso: python3 provar_telas_itens_iwd2.py COPIA DESTINO [--quantos 8] [--so-comparar] [--so-listar]      1 partida, ~1 min. OLHAR AS FOTOS.
Saida 0 = toda janela com o texto do jogo e historia nova; 1 = texto errado; 2 = falta prova.
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

import gerar_itens_iwd2 as g
import provar_colchetes_telas as c

p, E = c.p, c.E
SABER, TIPO, DESC = 0x42, 0x1C, 0x54
SO_DO_MOTOR = ("Não usável por:", "Usável por:")  # o motor escreve sozinho, depois do texto do item, a lista mais curta das duas


def itens_trocados(jogo, textos, novas):
    """{item: (numero do texto, tipo, bytes)} dos itens do override que mostram uma historia nova"""
    out = {}
    for f in sorted((Path(jogo) / "override").iterdir()):
        if f.suffix.lower() != ".itm":
            continue
        b = f.read_bytes()
        if b[:8] != b"ITM V1  ":
            continue
        n = struct.unpack_from("<I", b, DESC)[0]
        if n < len(textos) and g.partir(textos[n])[0] in novas:
            out[f.stem.lower()] = (n, struct.unpack_from("<H", b, TIPO)[0], b)
    return out


def escolher(itens, textos, quantos):
    """[item]: o de texto mais comprido de cada tipo, do maior para o menor, sem repetir texto"""
    ordem = sorted(itens, key=lambda k: (-len(textos[itens[k][0]]), k))
    tipos, vistos, out = set(), set(), []
    for k in ordem:
        n, tipo, _ = itens[k]
        if tipo in tipos or textos[n] in vistos:
            continue
        tipos.add(tipo), vistos.add(textos[n]), out.append(k)
    return out[:quantos]


def identificado(b):
    """o mesmo item, com o saber pedido em 0"""
    return b[:SABER] + b"\0\0" + b[SABER + 2:]


def postos(jogo, itens, nomes):
    """{arquivo da copia, caminho inteiro: bytes}; o nome segue a grafia do disco, porque o jogo abre pelo nome exato"""
    disco = {f.stem.lower(): f for f in (Path(jogo) / "override").iterdir() if f.suffix.lower() == ".itm"}
    return {disco[n]: identificado(itens[n][2]) for n in nomes}


def fases(nomes):
    out = [(800, "uvLog('comeca')")]
    out += [(500, E(f'ActionOverride(Player1,GiveItemCreate("{n.upper()}",Myself,1,0,0))')) for n in nomes]
    out += [(2500, "e:SelectEngine(inventoryScreen)")]
    for n in nomes:
        out += [(2500, f"uvItem('{n}')"), (900, f"uvLog('tela {n}.')"), (3500, "Infinity_PopMenu('ITEM_DESCRIPTION')")]
    return out + [(1500, "uvLog('fim')")]


def plano(z):
    """so letras, numeros e sinais: a quebra de linha vira '; ' no registro e as pontas somem. O registro corta a cada 300 bytes, as vezes no meio de uma letra com acento: so com os pedacos juntos ela volta"""
    z = z.encode("utf-8", "surrogateescape").decode("utf-8", "replace")
    return re.sub(r"[\s;]+", " ", z).strip()


def julgar(lido, nomes, itens, textos):
    """[(certo? ou None, texto)]"""
    out = []
    for k in nomes:
        n = itens[k][0]
        if k not in lido:
            out.append((None, f"{k} ({n}): a janela nao foi lida"))
        else:
            na_tela, certo = plano(lido[k]), plano(textos[n])
            igual = na_tela == certo or na_tela.startswith(tuple(f"{certo} {z}" for z in SO_DO_MOTOR))
            out.append((igual, f"{k} ({n}): {len(textos[n])} letras" + ("" if igual else f"; a janela diz {plano(lido[k])[:80]!r}")))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--quantos", type=int, default=8)
    ap.add_argument("--trocas", type=Path, default=g.TROCAS)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--so-listar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    textos = g.ler_tlk(o.copia / g.IDIOMA[0])
    novas = {n for n, _ in g.regras(json.loads(o.trocas.read_text(encoding="utf-8"))).values()}
    itens = itens_trocados(o.copia, textos, novas)
    nomes = escolher(itens, textos, o.quantos)
    print(f"{len(itens)} itens com historia nova; na tela: {' '.join(nomes)}")
    if not nomes:
        return 2
    if o.so_listar:
        return 0
    if not o.so_comparar:
        passos = " ".join(f"log:UVREF.tela.{n}[.] foto:{n}" for n in nomes) + " log:UVREF.fim"
        for z in p.rodar(o.copia, o.destino, {"telas": fases(nomes)}, {"telas": passos}, juntos=1, extra=c.VE, postos=postos(o.copia, itens, nomes)).values():
            print(*(y for y in z if y.startswith(("ERRO", "SEMITEM", "nao"))), sep="\n", end="")
    log = o.destino / "telas/jogo.log"
    js = julgar(c.ler(log.read_text(encoding="utf-8", errors="surrogateescape") if log.exists() else ""), nomes, itens, textos)
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRADO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
