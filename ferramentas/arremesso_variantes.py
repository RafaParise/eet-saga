#!/usr/bin/env python3
"""arremesso_variantes.py - P299 e P300: o que cada jogo da saga vende de arremesso e de municao, por encantamento e elemento (so le o jogo).

Loja -> jogo: conversa com StartStore -> criatura -> area; loja sem area (Black Pits, versoes por capitulo) vai pelo nome ou pela irma de mesmo comeco.
Encantamento = o do item (0x60); elemento = dano (efeito 12) que o ataque a distancia da. "sem fim" = estoque infinito.
Uso: python3 ferramentas/arremesso_variantes.py JOGO [--itens] [--conferir]     (~6 s)
  --itens     lista cada item de cada tipo, com variante e onde se vende
  --inimigos  P300: que encantamento fere os inimigos de cada jogo (efeito 120, na ficha e no que vestem)
  --conferir  P299 e P300: saida 1 se algum jogo nao vende a escada aprovada (docs/ARREMESSO-VARIANTES.md) ou se ha inimigo que um tipo de arremesso nao fira
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, ler_sto, res  # noqa: E402

JOGOS = ["Black Pits 1", "BG1", "Dragonspear", "Black Pits 2", "BG2", "Trono de Bhaal", "Icewind Dale 1", "Icewind Dale 2"]
# categoria do item -> tipo; as quatro primeiras e o dardo so contam se tem ataque a distancia (tipo 2 no cabecalho)
TIPOS = {0x10: "adaga", 0x19: "machado", 0x15: "martelo", 0x1D: "lanca", 0x18: "dardo", 0x0E: "bala", 0x05: "flecha", 0x1F: "virote",
         0x12: "funda", 0x0F: "arco", 0x1B: "besta"}
ARREMESSO = {0x10, 0x19, 0x15, 0x1D, 0x18}
ELEMENTOS = {1: "acido", 2: "frio", 4: "eletricidade", 8: "fogo", 0x20: "veneno", 0x40: "magia"}
# P300, tabela aprovada em 27/12/2026: {jogo: (ate que encantamento o liso se vende sem fim, {encantamento: elementos sem fim})}
QUATRO = ("fogo", "frio", "acido", "eletricidade")
TRES = QUATRO[:3]
ESCADA = {"Black Pits 1": (1, {1: TRES}), "BG1": (1, {1: TRES}), "Dragonspear": (2, {1: QUATRO, 2: QUATRO}), "Black Pits 2": (2, {1: QUATRO, 2: QUATRO}),
          "Icewind Dale 1": (2, {1: QUATRO, 2: QUATRO}), "BG2": (3, {2: QUATRO}), "Icewind Dale 2": (3, {2: QUATRO}), "Trono de Bhaal": (4, {3: QUATRO})}
# o degrau de cima, em estoque que acaba: {jogo: (encantamento, lojas; vazio = as melhores do jogo)}
POUCO = {"BG2": (4, ("ribald", "ribald3")), "Icewind Dale 1": (3, ())}
ARMAS_DE_TIRO = ("bow01", "bow03", "bow05", "xbow01", "xbow04", "slng01")
LANCADORES = {"funda", "arco", "besta"}
NO_DLG = re.compile(rb'StartStore\(\s*"([^"]*)"', re.I)


def jogo_da_area(a):
    if a.startswith("bp"):
        return "Black Pits 1"
    if a.startswith("oh"):  # oh1 a oh3: missoes da Neera, do Rasaad e do Dorn no BG1; oh4 a oh7: deles e da Hexxat no BG2; so oh8 e oh9 sao a arena (30/12: 99 itens da saga passavam por itens de arena)
        return "BG1" if a[2:3] in "123" else "Black Pits 2" if a[2:3] in "89" else "BG2"
    if a.startswith("bg"):
        return "BG1"
    if a.startswith("bd"):
        return "Dragonspear"
    if a.startswith("id"):
        return "Icewind Dale 1"
    if a.startswith("iw"):
        return "Icewind Dale 2"
    if re.match(r"ar[456]", a):
        return "Trono de Bhaal"
    return "BG2" if a.startswith("ar") else None


def variante(d):
    """(tipo, encantamento, elementos) ou None. d = bytes do ITM."""
    if d[:4] != b"ITM " or len(d) < 0x72:
        return None
    cat, = struct.unpack_from("<H", d, 0x1C)
    if cat not in TIPOS:
        return None
    enc, o, n, oe = struct.unpack_from("<IIHI", d, 0x60)
    els, dist = set(), False
    for i in range(n):
        p = o + 0x38 * i
        if p + 0x38 > len(d):
            break
        if cat in ARREMESSO and d[p] != 2:
            continue
        dist = True
        q, k = struct.unpack_from("<HH", d, p + 0x1E)
        for j in range(k, k + q):
            e = oe + 0x30 * j
            if e + 0x30 <= len(d):
                op, = struct.unpack_from("<H", d, e)
                tipo, = struct.unpack_from("<I", d, e + 8)
                if op == 12 and tipo >> 16 in ELEMENTOS:
                    els.add(ELEMENTOS[tipo >> 16])
                elif op == 25:
                    els.add("veneno")
    return (TIPOS[cat], enc, tuple(sorted(els))) if dist or cat not in ARREMESSO else None


def lojas_por_jogo(l):
    """{loja: {jogo}} e {loja sem jogo}"""
    abre = {n: {x.decode("latin1").lower() for x in NO_DLG.findall(l.ler(n, "dlg"))} for n in l.nomes("dlg")}
    conversa = {}
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0":
            conversa[n] = res(d[0x2CC:0x2D4])
    de = collections.defaultdict(set)
    for a in l.nomes("are"):
        d, j = l.ler(a, "are"), jogo_da_area(a)
        if d[:8] != b"AREAV1.0" or not j:
            continue
        o, q = struct.unpack_from("<IH", d, 0x54)
        for k in range(q):
            p = o + 0x110 * k
            for g in {res(d[p + 0x48:p + 0x50]), conversa.get(res(d[p + 0x80:p + 0x88]), "")}:
                for s in abre.get(g, ()):
                    de[s].add(j)
    sem = set()
    for s in l.nomes("sto"):
        if s in de:
            continue
        irmas = set().union(*(j for t, j in de.items() if s.rstrip("0123456789") == t.rstrip("0123456789") and len(s.rstrip("0123456789")) > 3), set())
        j = {"Black Pits 1"} if s.startswith("bp") else {"Black Pits 2"} if s.startswith("ohb") else irmas
        if j:
            de[s] = set(j)
        else:
            sem.add(s)
    return de, sem


def levantar(l):
    itens = {n: v for n in l.nomes("itm") if (v := variante(l.ler(n, "itm")))}
    de, sem = lojas_por_jogo(l)
    vende = collections.defaultdict(lambda: collections.defaultdict(dict))  # jogo -> item -> loja -> sem fim
    for s in l.nomes("sto"):
        d = l.ler(s, "sto")
        if d[:8] != b"STORV1.0" or not struct.unpack_from("<I", d, 0x10)[0] & 1:
            continue
        for i, _, infinito in ler_sto(d)[2]:
            if i in itens:
                for j in de.get(s, {"?"}):
                    vende[j][i][s] = infinito
    return itens, vende, sem


def exige(l, d, vestidos):
    """menor encantamento que fere a criatura (0 = arma comum), pelo efeito 120 da ficha e do que ela veste; imune a tudo que e magico = 99"""
    pede = 0

    def soma(p1, p2):
        nonlocal pede
        pede = max(pede, p1 + 1 if p2 == 0 else 1 if p2 == 2 else 0)
    o, n = struct.unpack_from("<II", d, 0x2C4)
    v2 = d[0x33]
    for i in range(n):
        p = o + i * (264 if v2 else 48)
        if p + 48 > len(d):
            break
        op, p1, p2 = struct.unpack_from("<I", d, p + 8)[0:1] + struct.unpack_from("<iI", d, p + 0x14) if v2 else struct.unpack_from("<H", d, p) + struct.unpack_from("<iI", d, p + 4)
        if op == 120:
            soma(p1, p2)
    slots, itens = struct.unpack_from("<I", d, 0x2B8)[0], struct.unpack_from("<I", d, 0x2BC)[0]
    # 0 a 8: elmo, armadura, escudo, luvas, aneis, amuleto, cinto, botas; 9: a primeira arma; 17: capa; 38 seria a arma magica
    for k in (*range(10), 17):
        if slots + 2 * k + 2 > len(d):
            break
        i, = struct.unpack_from("<h", d, slots + 2 * k)
        if i >= 0 and itens + 20 * i + 8 <= len(d):
            for p1, p2 in vestidos(res(d[itens + 20 * i:itens + 20 * i + 8])):
                soma(p1, p2)
    return pede


def inimigos(l):
    """{jogo: {encantamento exigido: {nome da criatura}}}, so hostil (EA 200 ou mais) posto em area ou criado pelo roteiro da area"""
    import functools

    @functools.cache
    def vestidos(n):
        d = l.ler(n, "itm")
        if d[:4] != b"ITM ":
            return ()
        oe, g, q = struct.unpack_from("<IHH", d, 0x6A)
        return tuple(struct.unpack_from("<iI", d, oe + 48 * j + 4) for j in range(g, g + q)
                     if oe + 48 * j + 48 <= len(d) and struct.unpack_from("<H", d, oe + 48 * j)[0] == 120)

    @functools.cache
    def ficha(n):
        d = l.ler(n, "cre")
        return (exige(l, d, vestidos), l.txt(struct.unpack_from("<i", d, 8)[0]) or n) if d[:8] == b"CRE V1.0" and d[0x270] >= 200 else None
    out = collections.defaultdict(lambda: collections.defaultdict(set))
    for a in l.nomes("are"):
        d, j = l.ler(a, "are"), jogo_da_area(a)
        if d[:8] != b"AREAV1.0" or not j:
            continue
        o, q = struct.unpack_from("<IH", d, 0x54)
        nomes = {res(d[o + 0x110 * k + 0x80:o + 0x110 * k + 0x88]) for k in range(q)}
        nomes |= {x.decode("latin1").lower() for x in re.findall(rb'"([A-Za-z0-9#_!-]{3,8})"', l.ler(res(d[0x94:0x9C]), "bcs"))}
        for n in nomes:
            f = ficha(n)
            if f:
                out[j][f[0]].add(f[1])
    return out


def rotulo(enc, els):
    return (f"+{enc}" if enc else "comum") + (" " + "/".join(els) if els else "")


def falta(itens, vende):
    """[(jogo, tipo, degrau)] da tabela aprovada sem ninguem a vender: sem fim na escada, com qualquer estoque no degrau de cima"""
    out = []
    for j in JOGOS:
        tem = collections.defaultdict(bool)  # variante -> sem fim
        for i, x in vende.get(j, {}).items():
            tem[itens[i]] |= any(x.values())
        liso, com = ESCADA[j]
        for t in TIPOS.values():
            quer = [(0, ())] if t in LANCADORES else [(e, ()) for e in range(liso + 1)] + [(e, (x,)) for e, xs in com.items() for x in xs]
            out += [(j, t, rotulo(*v)) for v in quer if not tem.get((t, *v))]
            if j in POUCO and t not in LANCADORES and (t, POUCO[j][0], ()) not in tem:
                out.append((j, t, rotulo(POUCO[j][0], ())))
    return out


def nao_fere(itens, vende, pede):
    """[(jogo, tipo, encantamento exigido)] de inimigo que o melhor liso a venda daquele tipo nao fere. 99 = imune a tudo que e magico: ai serve o comum"""
    out = []
    for j in JOGOS:
        for t in TIPOS.values():
            if t in LANCADORES:
                continue
            tem = {itens[i][1] for i in vende.get(j, {}) if itens[i][0] == t}
            out += [(j, t, e) for e in pede.get(j, {}) if (0 not in tem if e >= 99 else max(tem, default=-1) < e)]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    ap.add_argument("--itens", action="store_true")
    ap.add_argument("--conferir", action="store_true")
    ap.add_argument("--inimigos", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    if a.inimigos:
        x = inimigos(l)
        for j in JOGOS:
            print(f"{j}: " + ", ".join(f"{'+' + str(e) if e else 'comum'} {len(v)}" for e, v in sorted(x[j].items())))
            for e, v in sorted(x[j].items()):
                if e > 1:
                    print(f"   +{e}: " + "; ".join(sorted(v)[:14]))
        return 0
    itens, vende, sem = levantar(l)
    if a.conferir:
        f, n = falta(itens, vende), nao_fere(itens, vende, inimigos(l))
        for j, t, v in f:
            print(f"{j}: sem {t} {v} a venda")
        for j, t, e in n:
            print(f"{j}: nenhum {t} a venda fere quem exige +{e}")
        print(f"{len(f)} falta(s) na escada; {len(n)} inimigo(s) fora do alcance")
        return int(bool(f or n))
    if a.itens:
        for t in TIPOS.values():
            print(f"## {t}")
            for i, v in sorted(itens.items(), key=lambda x: (x[1][1], x[0])):
                if v[0] == t:
                    d = struct.unpack_from("<ii", l.ler(i, "itm"), 8)
                    onde = "; ".join(f"{j}:{'sem fim' if any(vende[j][i].values()) else 'conta'}" for j in JOGOS if i in vende.get(j, {}))
                    print(f"{i}\t{rotulo(*v[1:])}\t{(l.txt(d[1]) or l.txt(d[0]))[:44]}\t{onde or '-'}")
        return 0
    print("| Tipo | " + " | ".join(JOGOS) + " |\n|" + "---|" * (len(JOGOS) + 1))
    for t in TIPOS.values():
        cel = []
        for j in JOGOS:
            c = {}
            for i, x in vende.get(j, {}).items():
                if itens[i][0] == t:
                    r = itens[i][1:]
                    c[r] = c.get(r, False) or any(x.values())
            cel.append(", ".join(rotulo(*r) + ("" if c[r] else "*") for r in sorted(c)) or "NADA")
        print(f"| {t} | " + " | ".join(cel) + " |")
    print("\n* = estoque que acaba. Lojas sem jogo achado:", len(sem), " ".join(sorted(sem)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
