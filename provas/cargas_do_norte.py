#!/usr/bin/env python3
"""cargas_do_norte.py - P289: depois da partida de provar_itens_do_norte.py, com que carga o item comprado chega na mochila e que estoque sobra na loja (univo-core, 29/12/2026)
A quantidade do AddStoreItem vai multiplicada pelas cargas: o risco e virar varios itens de uma carga so. So le os saves.
Uso: python3 cargas_do_norte.py COPIA DESTINO      saida 0 = carga cheia e estoque 1; 1 = diferente; 2 = sem prova
"""
import re
import struct
import sys
from pathlib import Path

import provar_itens_do_norte as P


def na_mochila(gam, item):
    """[(cargas do 1o, 2o e 3o poder)] de cada copia do item com a equipe; le as fichas, porque a variavel do jogo tem o mesmo nome do item"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    out = []
    for i in range(n):
        co, ct = struct.unpack_from("<II", gam, o + 352 * i + 4)
        ficha = gam[co:co + ct]
        io, q = struct.unpack_from("<II", ficha, 0x2BC)
        for k in range(io, io + 20 * q, 20):
            if ficha[k:k + 8].split(b"\0")[0].decode("latin-1").lower() == item:
                out.append(struct.unpack_from("<3H", ficha, k + 10))
    return out


def nas_lojas(sav, copias):
    """{loja: {item: (estoque, carga)}} dos itens do Norte"""
    out = {}
    for nome, b in P.li.areas(sav).items():
        if nome.endswith(".sto") and b[:8] == b"STORV1.0":
            o, n = struct.unpack_from("<II", b, 0x34)
            for k in range(n):
                i = b[o + 28 * k:o + 28 * k + 8].split(b"\0")[0].decode("latin-1").lower()
                if i in copias:
                    out.setdefault(nome[:-4], {})[i] = (struct.unpack_from("<I", b, o + 28 * k + 20)[0], struct.unpack_from("<H", b, o + 28 * k + 10)[0])
    return out


def cargas_do_tph(tph):
    """{(loja, copia): quantidade escrita no AddStoreItem}"""
    return {(s, i): int(q) for s, i, q in re.findall(r'AddStoreItem\("(\w+)","(uv\w\d{3})",(\d+)', tph)}


def main(argv):
    copia, destino = Path(argv[0]), Path(argv[1])
    tph = (P.c.EET / "mods/univo_eet/lib/itens_do_norte.tph").read_text(encoding="utf-8")
    de, quer = P.c.copias(tph), cargas_do_tph(tph)
    _, _, compra = P.escolher(tph, P.Leitor(copia))
    s = P.v.ultimo(destino / "partida/salvou4")
    if not s:
        print("SEM PROVA: a partida nao salvou no fim")
        return 2
    gam, sav = (next(p for p in Path(s).iterdir() if p.name.lower() == f"baldur.{x}").read_bytes() for x in ("gam", "sav"))
    ruim = 0
    for loja, o in compra.items():
        tem = na_mochila(gam, de[o])
        certo = len(tem) == 1 and (quer[loja, de[o]] < 2 or tem[0][0] == quer[loja, de[o]])
        ruim += not certo
        print(f"{loja}: {o} ({de[o]}), quantidade {quer[loja, de[o]]} no roteiro, na mochila {tem}: {'certo' if certo else 'DIFERENTE'}")
    lojas = nas_lojas(sav, set(de.values()))
    for _, _, loja in P.VISITA:
        varias = {i: x for i, x in lojas.get(loja, {}).items() if quer.get((loja, i), 1) > 1}
        fora = {i: (x, quer[loja, i]) for i, x in varias.items() if x != (1, quer[loja, i])}
        print(f"{loja}: {len(lojas.get(loja, {}))} itens do Norte, {len(varias)} de varias cargas; estoque ou carga diferente de (1, cheia): {fora or 'nenhum'}")
        ruim += bool(fora)
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
