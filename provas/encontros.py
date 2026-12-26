#!/usr/bin/env python3
"""encontros.py - todos os encontros que o jogo sorteia, em 100% das áreas (P239 e P240; univo-core, 26/12/2026)

Quatro origens, porque cada uma se conserta num lugar:
  ponto      ponto de surgimento da área (.are): até 10 criaturas, quantas saem e o máximo
  descanso   quem interrompe o descanso na área (.are)
  viagem     emboscada no caminho entre dois lugares do mapa (.wmp): área sorteada e chance
  roteiro    roteiro de área que sorteia (RandomNum) e cria criatura: a ler um a um, pode ser da história
Só lê. O que um roteiro sem sorteio cria é da história ou de missão: fica de fora e intacto.
Uso: python3 encontros.py JOGO [--lista] [--pobres N]
     --pobres N   só os que hoje soltam no máximo N criaturas de uma vez, ou sempre a mesma criatura
Saída 0 = nenhum encontro pobre; 1 = há; 2 = não deu para ler.
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))

POUCO = 2  # "nunca um ou dois gibberlings contra 6 a 8 personagens"


def s8(b):
    return b[:8].split(b"\0")[0].decode("latin1").lower()


def pontos(d):
    """[(nome, criaturas, base, máximo, ligado)] dos pontos de surgimento de uma área."""
    o, q = struct.unpack_from("<II", d, 0x60)
    for z in range(o, o + 200 * q, 200):
        k, base = struct.unpack_from("<HH", d, z + 0x74)
        mx, liga = struct.unpack_from("<HH", d, z + 0x84)
        yield (d[z:z + 32].split(b"\0")[0].decode("latin1"), [c for j in range(min(k, 10)) if (c := s8(d[z + 0x24 + 8 * j:]))], base, mx, liga)


def descanso(d):
    """(criaturas, dificuldade, máximo, ligado, chance de dia, chance de noite) ou None."""
    o, = struct.unpack_from("<I", d, 0xC0)
    if not o or o + 0xAC > len(d):
        return None
    k, dif = struct.unpack_from("<HH", d, o + 0x98)
    mx, liga, dia, noite = struct.unpack_from("<HHHH", d, o + 0xA4)
    cr = [c for j in range(min(k, 10)) if (c := s8(d[o + 0x48 + 8 * j:]))]
    return (cr, dif, mx, liga, dia, noite) if cr else None


def viagens(d):
    """{área de emboscada: [(chance, quantos caminhos)]} de um .wmp."""
    saida = collections.defaultdict(collections.Counter)
    n, om = struct.unpack_from("<II", d, 8)
    for m in range(n):
        ol, nl = struct.unpack_from("<II", d, om + 0xB8 * m + 0x28)
        for z in range(ol, ol + 0xD8 * nl, 0xD8):
            chance, = struct.unpack_from("<I", d, z + 0x54)
            for a in {s8(d[z + 0x2C + 8 * j:]) for j in range(5)} - {""}:
                if chance:
                    saida[a][chance] += 1
    return saida


def roteiros(texto, sorteio, criar):
    """criaturas que um roteiro compilado cria, se em algum bloco dele há RandomNum (uns sorteiam num bloco e criam noutro)."""
    if not any(re.search(rf"TR\n{t} ", texto) for t in sorteio):
        return []
    return [x.lower() for n, corpo in re.findall(r"AC\n(\d+)OB(.*?)AC\n", texto, re.S) if int(n) in criar for x in re.findall(r'"([^"]+)"', corpo.rsplit("OB\n", 1)[-1])[:1]]


def ids(txt, nomes):
    return {int(m[1], 0) for m in re.finditer(r"^\s*(0x[0-9a-fA-F]+|\d+)\s+(\w+)\(", txt, re.M) if m[2].lower().startswith(nomes)}


def grupos(leitor):
    """{grupo: (poder, [criaturas])} do spawngrp.2da: no BG2 o ponto cita um grupo (RDKOBOLD), não uma ficha."""
    if "spawngrp" not in {n.lower() for n in leitor.nomes("2da")}:
        return {}
    nomes, *ls = [x.split() for x in leitor.ler("spawngrp", "2da").decode("latin1").splitlines()[2:] if x.strip()]
    forca = next(x[1:] for x in ls if x[0].lower() == "difficulty")
    return {n.lower(): (int(forca[i]), [x[i + 1].lower() for x in ls if x[0].isdigit() and len(x) > i + 1 and x[i + 1] != "*"]) for i, n in enumerate(nomes)}


def medir(leitor):
    tr = ids(leitor.ler("trigger", "ids").decode("latin1"), ("randomnum",))
    ac = ids(leitor.ler("action", "ids").decode("latin1"), ("createcreature",))
    gr = grupos(leitor)
    areas, linhas, dono = sorted(leitor.nomes("are")), [], collections.defaultdict(set)
    for n in areas:
        d = leitor.ler(n, "are")
        if len(d) < 0x11C:
            continue
        dono[s8(d[0x94:])].add(n.lower())
        linhas += [("ponto", n.lower(), nome, [x for c in cr for x in gr.get(c, (0, [c]))[1]], mx if liga else 0) for nome, cr, _, mx, liga in pontos(d)]
        if (r := descanso(d)) and r[3] and (r[4] or r[5]):
            linhas.append(("descanso", n.lower(), f"{r[4]}% dia, {r[5]}% noite", r[0], r[2]))
    for n in leitor.nomes("bcs"):
        if n.lower() in dono and n:
            cr = roteiros(leitor.ler(n, "bcs").decode("latin1"), tr, ac)
            if cr:
                linhas += [("roteiro", a, n.lower(), cr, None) for a in sorted(dono[n.lower()])]
    for n in leitor.nomes("wmp"):
        for a, c in viagens(leitor.ler(n, "wmp")).items():
            linhas.append(("viagem", a, f"{n.lower()}: " + ", ".join(f"{q} caminhos a {p}%" for p, q in sorted(c.items())), [], None))
    return areas, linhas


def poder(d):
    """O campo que o motor divide na conta do surgimento: 0x18 da ficha (gibberling 4, lobo 7)."""
    return struct.unpack_from("<I", d, 0x18)[0] if d[:4] == b"CRE " else 0


def nascem(base, soma, forca, mx):
    """A conta do motor (docs/ENCONTROS-FORMULA.md da EET, lida no executável): base x soma dos níveis da equipe / 100 / poder, de 1 até o máximo."""
    return min(mx, max(1, base * soma // 100 // forca)) if forca else mx


def base_para(n, soma, forca):
    """A base que dá n criaturas desse poder a uma equipe com essa soma de níveis."""
    return -(-100 * n * forca // soma)


def curtos(leitor, soma, minimo):
    """(pontos ligados, os que com NENHUMA criatura da lista chegam a `minimo`) para uma equipe com essa soma de níveis."""
    fichas, forca, todos, faltam = {n.lower() for n in leitor.nomes("cre")}, {g: p for g, (p, _) in grupos(leitor).items()}, 0, []
    for n in sorted(leitor.nomes("are")):
        d = leitor.ler(n, "are")
        for nome, cr, base, mx, liga in pontos(d) if len(d) >= 0x11C else ():
            if not (liga and mx and cr):
                continue
            todos += 1
            for c in cr:
                if c not in forca:
                    forca[c] = poder(leitor.ler(c, "cre")) if c in fichas else 0
            if (q := max(nascem(base, soma, forca[c], mx) for c in cr)) < minimo:
                faltam.append((n.lower(), nome, base, mx, {c: forca[c] for c in cr}, q))
    return todos, faltam


def pobre(linha, n=POUCO):
    tipo, _, _, cr, mx = linha
    return tipo in ("ponto", "descanso") and bool(mx) and bool(cr) and (mx <= n or len(set(cr)) == 1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--lista", action="store_true")
    ap.add_argument("--soma", type=int, metavar="S", help="soma dos níveis da equipe (6 de nível 1 = 6): que pontos criam menos que --minimo")
    ap.add_argument("--minimo", type=int, default=6, metavar="N")
    ap.add_argument("--pobres", type=int, metavar="N")
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        print(f"{a.jogo}: não é pasta de jogo")
        return 2
    import lojas_itens
    leitor = lojas_itens.Leitor(a.jogo)
    if a.soma:
        todos, faltam = curtos(leitor, a.soma, a.minimo)
        for ar, nome, base, mx, f, q in faltam if a.lista else ():
            print(f"{ar} [{nome}] cria até {q}: base {base} máx {mx} poder {f}")
        onde = collections.Counter(x[0][:2] for x in faltam)
        teto = sum(x[3] < a.minimo for x in faltam)
        print(f"soma {a.soma}: {len(faltam)} de {todos} pontos criam menos de {a.minimo} ({dict(sorted(onde.items()))}); em {teto} deles o próprio máximo impede")
        return 1 if faltam else 0
    areas, linhas = medir(leitor)
    if not areas:
        print("nenhuma área lida")
        return 2
    n = a.pobres or POUCO
    ruins = [x for x in linhas if pobre(x, n)]
    if a.lista or a.pobres:
        for t, ar, nome, cr, mx in sorted(ruins if a.pobres else linhas):
            print(f"{ar} {t} [{nome}] máx {'-' if mx is None else mx}: {' '.join(sorted(set(cr)))}")
    print(f"{len(areas)} áreas lidas")
    for t in ("ponto", "descanso", "viagem", "roteiro"):
        do = [x for x in linhas if x[0] == t]
        pref = collections.Counter(re.match(r"[a-z]*", x[1])[0] for x in {(y[0], y[1]) for y in do})
        print(f"  {t}: {len(do)} em {len({x[1] for x in do})} áreas ({', '.join(f'{k} {v}' for k, v in sorted(pref.items()))}); pobres {sum(pobre(x, n) for x in do)}")
    print(f"{len(ruins)} encontros pobres: até {n} criaturas, ou sempre a mesma")
    return 1 if ruins else 0


if __name__ == "__main__":
    sys.exit(main())
