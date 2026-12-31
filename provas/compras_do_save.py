#!/usr/bin/env python3
"""compras_do_save.py - o que a equipe do Rafael passou a ter entre uma luta e outra das Black Pits, com o preco e se alguma loja de la vende; e a ficha com que ela entra na campanha. So le (P115, univo-core, 30/12/2026)

O save guarda o que cada um TEM, nao o recibo: item novo que loja das Black Pits (bp*.sto) vende conta como 'a venda'; o resto veio de bau, de inimigo ou de premio. Municao e contada por unidade.
Uso: python3 compras_do_save.py PASTA_BPSAVE SAVE_DO_COMECO_DO_BG1 [--jogo ~/Jogos/_prova-congelada]      Saida 0 = leu; 2 = faltou save
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

import equipe_do_save as es


def ordem(p):
    """0 - Inicio, 1a Luta ... 18a Luta"""
    return int(re.match(r"\d+", p.name)[0])


def posses(gam):
    c = collections.Counter()
    for _, f in es.equipe(gam):
        for parte in es.itens(f):
            for r, n in parte:
                c[r] += max(1, n) if empilha(r) else 1
    return c


def empilha(r):
    return r[:4] in ("AROW", "BOLT", "BULL", "DART", "POTN") or r in ("HAMM02", "AX1H04", "DAGG05")


def novos(antes, depois):
    return {r: n - antes[r] for r, n in depois.items() if n > antes[r]}


def vende(sto):
    """itens a venda numa loja"""
    o, n = struct.unpack_from("<II", sto, 0x34)
    return {es.txt(sto[o + 28 * i:o + 28 * i + 8]).upper() for i in range(n)}


def mais_novo(p):
    """o .gam mais adiantado da pasta, pelo relogio do jogo: ha pasta de luta com mais de um save, e a data do arquivo e a da copia"""
    return max((x for x in p.rglob("*") if x.suffix.lower() == ".gam"), key=lambda x: struct.unpack_from("<I", x.read_bytes(), 8)[0], default=None)


def pericias(f):
    """{numero da pericia: pontos} dos efeitos 233"""
    t = 264 if f[0x33] else 48
    o, n = struct.unpack_from("<II", f, 0x2C4)
    out = {}
    for i in range(n):
        e = f[o + t * i:o + t * i + t]
        op, = struct.unpack_from("<I", e, 8) if t == 264 else struct.unpack_from("<H", e)
        if op == 233:
            a, b = struct.unpack_from("<iI", e, 0x14) if t == 264 else struct.unpack_from("<iI", e, 4)
            out[b] = a & 7
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bpsave", type=Path)
    ap.add_argument("comeco", type=Path)
    ap.add_argument("--jogo", type=Path, default=Path.home() / "Jogos/_prova-congelada")
    a = ap.parse_args(argv)
    nome = es.Nomes(a.jogo)
    nomes = [x[0] if isinstance(x, tuple) else x for x in nome.l.nomes("sto")]
    loja = set().union(*(vende(nome.l.ler(n, "sto")) for n in nomes if n.lower().startswith("bp")))
    preco = lambda r: struct.unpack_from("<I", d, 0x34)[0] if (d := nome.l.ler(r.lower(), "itm")) else 0  # noqa: E731
    gam = mais_novo
    antes, falta = None, 0
    print(f"# O que a equipe comprou e com que entra na campanha\n\nGerado por `compras_do_save.py`. Itens que as lojas das Black Pits vendem: {len(loja)}. Preço = o de tabela do item, não o cobrado.\n")
    for p in [*sorted((x for x in a.bpsave.iterdir() if x.is_dir()), key=ordem), a.comeco]:
        g = gam(p)
        if not g:
            falta += 1
            continue
        b = g.read_bytes()
        tem, ouro = posses(b), struct.unpack_from("<I", b, 0x18)[0]
        if antes is not None:
            v = novos(antes, tem)
            diz = lambda xs: "; ".join(f"{nome(r, 'itm')}{f' x{n}' if n > 1 else ''} ({preco(r)})" for r, n in sorted(xs, key=lambda x: -preco(x[0]))) or "nada"  # noqa: E731
            print(f"## Antes de: {'Campanha (Fortaleza da Vela)' if p == a.comeco else p.name}, ouro {ouro}\n- À venda: {diz([x for x in v.items() if x[0] in loja])}\n- Achado ou prêmio: {diz([x for x in v.items() if x[0] not in loja])}\n")
        antes = tem
    if g:
        w = {}
        for x in nome.l.ler("weapprof", "2da").decode("latin1").splitlines()[3:]:
            c = x.split()
            if len(c) > 3 and c[1].isdigit():
                w[int(c[1])] = c[0]
        print("## A ficha de entrada na campanha\n")
        for quem, f in es.equipe(g.read_bytes()):
            at = struct.unpack_from("7B", f, 0x238)
            print(f"- **{quem}**, {es.CLASSE.get(f[0x273])} {f[0x234]}: FOR {at[0]}{f'/{at[1]}' if at[1] else ''} INT {at[2]} SAB {at[3]} DES {at[4]} CON {at[5]} CAR {at[6]}, vida {struct.unpack_from('<H', f, 0x26)[0]}; perícias: " + ", ".join(f"{w.get(k, k)} {n}" for k, n in sorted(pericias(f).items()) if n))
    return 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
