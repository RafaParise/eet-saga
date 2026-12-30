#!/usr/bin/env python3
"""defesa_por_tipo.py - P310, componente 2390: resistencia dos inimigos a corte, esmagamento, perfuracao e projetil, contra a tabela 44 do Player's Handbook (so le).

  defesa_por_tipo.py JOGO              confere: bala de funda com esmagamento, ninguem com projetil acima da perfuracao, geleia ocre com 50 de corte. Saida 1 se faltar
  defesa_por_tipo.py JOGO --jogos      media por jogo da saga, como esta e como fica com o 2390
  defesa_por_tipo.py JOGO --ca         armadura por tipo de dano: media dos inimigos em cada jogo (positivo = mais dificil de acertar)
  defesa_por_tipo.py JOGO --md ARQ [--originais PASTA...]   ficha por especie: 100% dos inimigos com resistencia que muda com o tipo de dano, e quantas vem assim do jogo original
"""
import argparse
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from balanco_armas import RES, alcance, efeitos, resistencias  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

TIPOS = ("corte", "esm", "perf", "dist")
FICA = {"ppsanik"}  # a fraqueza dele a projetil e da cena
BALA, PROJETIL, ESMAGAMENTO = 14, 4, 2
CA = {"corte": (8, 0x50), "esm": (1, 0x4A), "perf": (4, 0x4E), "dist": (2, 0x4C)}  # bit do efeito 0 e lugar na ficha
RAIZ = Path(__file__).resolve().parent.parent
ORIGINAIS = [RAIZ / n for n in ("Baldur's Gate Enhanced Edition", "Baldur's Gate II Enhanced Edition", "Icewind Dale Enhanced Edition")]


def ids(l, nome):
    o = {}
    for x in l.ler(nome, "ids").decode("latin1").splitlines():
        p = x.split(None, 1)
        try:
            o[int(p[0], 0)] = p[1].strip()
        except (ValueError, IndexError):
            pass
    return o


def natural(d):
    """resistencias da propria ficha, sem o que veste"""
    return tuple(struct.unpack_from("<b", d, RES[t][0])[0] for t in TIPOS)


def corrigida(nome, v, ocre):
    """a mesma conta do 2390"""
    if nome in FICA:
        return v
    c, e, p, x = v
    return max(c, 50) if ocre else c, e, p, min(x, p)


def balas(l):
    """[(item, tipo de dano)] de toda bala de funda"""
    out = []
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if len(d) > 0x71 and struct.unpack_from("<H", d, 0x1C)[0] == BALA:
            o, q = struct.unpack_from("<IH", d, 0x64)
            out += [(n, struct.unpack_from("<H", d, o + 56 * i + 0x1C)[0]) for i in range(q)]
    return out


def fichas(l):
    """{nome: (bytes, e geleia ocre)} de toda criatura"""
    r, c = ids(l, "race"), ids(l, "class")
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0" and len(d) > 0x2D3:
            yield n, d, r.get(d[0x272], f"raca {d[0x272]}"), c.get(d[0x273], f"classe {d[0x273]}")


def faltam(l):
    ruim = [f"{n}: bala de funda com dano de projetil" for n, t in balas(l) if t == PROJETIL]
    lidas = 0
    for n, d, r, c in fichas(l):
        lidas += 1
        v = natural(d)
        if (w := corrigida(n, v, r == "SLIME" and c == "OCRE_JELLY")) != v:
            ruim.append(f"{n}: {v} devia ser {w}")
    return ruim, lidas


def por_jogo(l):
    """{jogo: (inimigos, medias de hoje, medias com o 2390)}"""
    out, cache = {}, {}
    todas = {n: (d, r == "SLIME" and c == "OCRE_JELLY") for n, d, r, c in fichas(l)}
    for j, t in alcance(l).items():
        a, b = [], []
        for n in t["cre"]:
            if n in todas and (d := todas[n][0])[0x270] >= 200 and struct.unpack_from("<I", d, 0x14)[0]:
                a.append([resistencias(l, d, cache)[k] for k in TIPOS])
                e = bytearray(d)
                struct.pack_into("<4b", e, 0x60, *corrigida(n, natural(d), todas[n][1]))
                b.append([resistencias(l, bytes(e), cache)[k] for k in TIPOS])
        if a:
            out[j] = len(a), [sum(x) / len(a) for x in zip(*a)], [sum(x) / len(b) for x in zip(*b)]
    return out


def ca_do_item(l, nome, cache):
    """[(pontos, tipos)] do que a peca da so contra alguns tipos de dano"""
    if nome not in cache:
        b, cache[nome] = l.ler(nome, "itm"), []
        if b[:4] == b"ITM " and len(b) >= 0x72:
            oe, ini, q = struct.unpack_from("<IHH", b, 0x6A)
            cache[nome] = [(p1, p2) for op, p1, p2, *_ in efeitos(b, oe + 0x30 * ini, q) if op == 0 and 0 < p2 < 16]
    return cache[nome]


def ca_por_jogo(l):
    out, cache = {}, {}
    for j, t in alcance(l).items():
        v = []
        for n in t["cre"]:
            d = l.ler(n, "cre")
            if d[:8] != b"CRE V1.0" or d[0x270] < 200 or not struct.unpack_from("<I", d, 0x14)[0]:
                continue
            r = {k: struct.unpack_from("<h", d, o)[0] for k, (_, o) in CA.items()}
            s, i = struct.unpack_from("<II", d, 0x2B8)
            for k in (*range(9), *range(13, 21)):  # sem as armas
                if s + 2 * k + 2 <= len(d) and (x := struct.unpack_from("<h", d, s + 2 * k)[0]) >= 0 and i + 20 * x + 8 <= len(d):
                    for p1, p2 in ca_do_item(l, res(d[i + 20 * x:i + 20 * x + 8]), cache):
                        for c, (bit, _) in CA.items():
                            r[c] += p1 if p2 & bit else 0
            v.append(r)
        if v:
            out[j] = len(v), [sum(x[c] for x in v) / len(v) for c in TIPOS]
    return out


def especies(l, originais):
    """{(raca, classe, hoje, fica): (nomes na tela, quantas fichas, quantas iguais ao original)} de quem resiste diferente conforme o tipo"""
    antes = defaultdict(set)
    for o in originais:
        for n, d, *_ in fichas(Leitor(o)):
            antes[n].add(natural(d))
    g = defaultdict(lambda: [Counter(), 0, 0])
    for n, d, r, c in fichas(l):
        v = natural(d)
        w = corrigida(n, v, r == "SLIME" and c == "OCRE_JELLY")
        if (len(set(v)) > 1 or v != w) and (d[0x270] >= 200 or struct.unpack_from("<I", d, 0x14)[0]):
            x = g[r, c, v, w]
            x[0][l.txt(struct.unpack_from("<i", d, 8)[0]) or n] += 1
            x[1] += 1
            x[2] += v in antes[n]
    return g


def pagina(l, originais):
    um = lambda v: " / ".join(str(x) for x in v)  # noqa: E731
    s = ["# Resistência dos inimigos por tipo de dano (P310)", "", "Gerado por `ferramentas/defesa_por_tipo.py JOGO --md`; não editar à mão. Ordem dos números: corte / esmagamento / perfuração / projétil, em %.", "",
         "Regra do componente 2390: flecha e virote são de perfuração e bala de funda é de esmagamento (*Player's Handbook*, tabela 44, https://regalgoblins.com/2erules/PHB/DD01624.htm). Ninguém resiste ao projétil mais do que à perfuração; o número só desce.",
         "A geleia ocre passa a sofrer metade do corte (Baldur's Gate 3, https://bg3.wiki/wiki/Ochre_Jelly).", "", "| Jogo | Inimigos | Hoje | Com o 2390 |", "|---|---|---|---|"]
    s += [f"| {j} | {q} | {um(f'{x:.1f}' for x in a)} | {um(f'{x:.1f}' for x in b)} |" for j, (q, a, b) in por_jogo(l).items()]
    s += ["", "## Armadura por tipo de dano", "Média dos inimigos, em pontos; positivo = mais difícil de acertar. As armaduras do jogo seguem a tabela 52 do livro (malha +2 / -2 / 0, placas completas +4 / 0 / +3, couro 0 / 0 / -2), e nelas o projétil já vale o mesmo que a perfuração.",
          "A perfuração sai ganhando do corte: acerta mais fácil quem veste malha ou placas.", "", "| Jogo | Inimigos | corte / esmagamento / perfuração / projétil |", "|---|---|---|"]
    s += [f"| {j} | {q} | {um(f'{x:+.2f}' for x in v)} |" for j, (q, v) in ca_por_jogo(l).items()]
    s += ["", "## Ficha por espécie", "", "| Espécie (raça, classe) | Nomes | Fichas | Hoje | Fica | Iguais ao original |", "|---|---|---|---|---|---|"]
    for (r, c, v, w), (nomes, q, o) in sorted(especies(l, originais).items()):
        s.append(f"| {r}, {c} | {', '.join(n for n, _ in nomes.most_common(4))} | {q} | {um(v)} | {'**' + um(w) + '**' if w != v else 'igual'} | {o} |")
    return "\n".join(s) + "\n"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo")
    a.add_argument("--jogos", action="store_true")
    a.add_argument("--ca", action="store_true")
    a.add_argument("--md")
    a.add_argument("--originais", nargs="*", default=ORIGINAIS)
    a = a.parse_args(argv)
    l = Leitor(a.jogo)
    if a.jogos:
        for j, (q, x, y) in por_jogo(l).items():
            print(f"{j:16}{q:>6}  hoje " + " ".join(f"{t} {v:4.1f}" for t, v in zip(TIPOS, x)) + "   fica " + " ".join(f"{v:4.1f}" for v in y))
        return 0
    if a.ca:
        for j, (q, v) in ca_por_jogo(l).items():
            print(f"{j:16}{q:>6}  " + " ".join(f"{t} {x:+.2f}" for t, x in zip(TIPOS, v)))
        return 0
    if a.md:
        Path(a.md).write_text(pagina(l, [o for o in a.originais if (Path(o) / "chitin.key").exists()]), encoding="utf-8")
        return 0
    ruim, lidas = faltam(l)
    print(*ruim[:40], sep="\n")
    print(f"{lidas} criaturas e {len(balas(l))} balas lidas, {len(ruim)} fora da regra")
    return 2 if not lidas else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
