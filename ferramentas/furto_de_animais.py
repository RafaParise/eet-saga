#!/usr/bin/env python3
"""furto_de_animais.py - P355 da EET: que animais da saga tem o que furtar, e o que o motor faz com cada um.

O motor furta o que esta na mochila, nos lugares rapidos e no pescoco, dedos e afins, se o item se pode largar, e cada lugar pede uma pericia (SLTSTEAL.2DA); e, por sorteio, ouro. Animal e GENERAL 2 na ficha.
So conta quem aparece no jogo: posto numa area ou criado por roteiro ou conversa.
Uso: python3 ferramentas/furto_de_animais.py JOGO [--documento SAIDA.md]
"""
import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402

LUGARES = ["elmo", "armadura", "escudo", "luvas", "anel esquerdo", "anel direito", "amuleto", "cinto", "botas", "arma 1", "arma 2", "arma 3", "arma 4", "municao 1", "municao 2", "municao 3", "municao 4",
           "capa", "rapido 1", "rapido 2", "rapido 3", *[f"mochila {i}" for i in range(1, 17)], "arma magica"]


def itens(d):
    """[(lugar, item, marcas do item na ficha)]"""
    lo, io, ni = struct.unpack_from("<I", d, 0x2B8)[0], *struct.unpack_from("<II", d, 0x2BC)
    out = []
    for k, lugar in enumerate(LUGARES):
        if lo + 2 * k + 2 > len(d):
            break
        i, = struct.unpack_from("<h", d, lo + 2 * k)
        if 0 <= i < ni:
            p = io + 20 * i
            out.append((lugar, res(d[p:p + 8]), struct.unpack_from("<I", d, p + 16)[0]))
    return out


def aparecem(l):
    """as fichas postas em alguma area ou citadas por roteiro, conversa, feitico ou campanha"""
    from vender_o_resto import CRIA, atores_are, textos_dlg
    cres, out = set(l.nomes("cre")), set()
    for n in l.nomes("are"):
        d = l.ler(n, "are")
        if d[:8] == b"AREAV1.0":
            out |= atores_are(d) & cres
    for ext in ("bcs", "dlg"):
        for n in l.nomes(ext):
            d = l.ler(n, ext)
            t = d if ext == "bcs" else textos_dlg(d).encode("latin-1", "replace")
            out |= {m.lower().decode("latin-1") for m in CRIA.findall(t)} & cres
    return out


def levantar(l):
    """[(ficha, nome, ouro, defesa contra punga, [(lugar, item, nome)])] dos animais"""
    out = []
    for n in sorted(l.nomes("cre")):
        d = l.ler(n, "cre") or b""
        if d[:8] != b"CRE V1.0" or d[0x271] != 2:
            continue
        tira = []
        for lugar, i, marcas in itens(d):
            b = l.ler(i, "itm") or b""
            if len(b) < 0x72 or marcas & 10 or lugar.startswith("arma") or not struct.unpack_from("<I", b, 0x18)[0] & 4:  # marcas da ficha: 2 nao se furta, 8 nao se larga (sai() da pericias.c); item: 4 = pode-se largar
                continue
            nome = l.txt(struct.unpack_from("<i", b, 0xC)[0]) or l.txt(struct.unpack_from("<i", b, 8)[0])
            tira.append((lugar, i, nome))
        out.append((n, l.txt(struct.unpack_from("<i", d, 8)[0]), struct.unpack_from("<I", d, 0x1C)[0], d[0x6A], tira))
    return out


def main(a):
    if not a:
        print(__doc__)
        return 2
    l = Leitor(Path(a[0]))
    bichos = levantar(l)
    vivos = aparecem(l)
    bichos = [b for b in bichos if b[0].lower() in vivos]
    com = [b for b in bichos if b[4] or b[2]]
    print(len(bichos), "animais;", sum(bool(b[4]) for b in bichos), "com item que se furta;", sum(bool(b[2]) for b in bichos), "com ouro")
    print(collections.Counter(i for b in bichos for _, i, _ in b[4]).most_common(12))
    if len(a) == 3 and a[1] == "--documento":
        t = ["# O que se furta de animal (P355)", "", f"Gerado por `ferramentas/furto_de_animais.py`. Animal = GENERAL 2 na ficha (`GENERAL.IDS`). De {len(bichos)} fichas de animal que aparecem na saga, {len(com)} têm item ou ouro. Fonte: as fichas do próprio jogo.", "",
             "Quem não está aqui não tem nada: o motor responde que não havia o que furtar, e o ladrão se abaixa do mesmo jeito.", "", "| Ficha | Nome | Ouro | Defesa contra punga | Itens |", "|---|---|---|---|---|"]
        t += [f"| {n} | {nome} | {ouro} | {pp} | {'; '.join(f'{x[2]} (`{x[1]}`, {x[0]})' for x in tira) or '-'} |" for n, nome, ouro, pp, tira in com]
        Path(a[2]).write_text("\n".join(t) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
