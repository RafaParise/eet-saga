#!/usr/bin/env python3
"""pericias_iwd2.py [JOGO] [--md ARQUIVO] - P90: as 16 pericias lidas do Icewind Dale 2 original, e o que o IWD2_EET pos no lugar de cada fala que pedia pericia (so le).
Tabelas do original: SKILLS, SKILCOST (custo 1 = de classe, 2 = de fora, 0 = proibida) e SKILLPTS. Falas: gatilho CheckSkill de cada .dlg, casado pela ordem com o mesmo .dlg instalado no JOGO.
Saida 0 = leu tudo e nenhuma conversa instalada ainda usa CheckSkill; 1 = sobrou CheckSkill, que o motor do BG2:EE nao conhece."""
import argparse
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from chave_jogo import K  # noqa: E402

IWD2 = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/Icewind Dale 2"
DLG, DA2 = 0x3F3, 0x3F4
CLASSES = {"BBN": "bárbaro", "BRD": "bardo", "CLR": "clérigo", "DRD": "druida", "FTR": "guerreiro", "MNK": "monge", "PAL": "paladino", "RGR": "patrulheiro", "ROG": "ladino", "SOR": "feiticeiro", "WIZ": "mago"}
NOMES = {"KNOWLEDGE": "KNOWLEDGE_ARCANA", "6": "BLUFF"}  # duas falas do original escrevem a pericia de outro jeito; na do 6 os campos estao trocados
SKILL = re.compile(r"(!?CheckSkill(?:GT|LT)?)\(([^,]*),([^,]*),\s*([^)]*?)\s*\)", re.I)
STAT = re.compile(r"!?CheckStat(?:GT|LT)?\([^,]*,\s*-?\d+\s*,\s*(\w+)\s*\)", re.I)


class Original(K):
    """o chitin.key do IWD2 vem em maiusculas"""
    def __init__(s, j):
        s.j, s.r = Path(j), {}
        b = (s.j / "CHITIN.KEY").read_bytes()
        nb, nr, ob, orr = struct.unpack_from("<IIII", b, 8)
        s.bif = [b[o:o + n].rstrip(b"\0").decode("latin1").replace("\\", "/") for _, o, n, _ in (struct.unpack_from("<IIHH", b, ob + 12 * i) for i in range(nb))]
        for i in range(nr):
            n, t, loc = struct.unpack_from("<8sHI", b, orr + 14 * i)
            s.r[(n.rstrip(b"\0").decode("latin1").upper(), t)] = loc

    def tabela(s, n):
        ls = [x.split() for x in s.ler(n, DA2).decode("latin1").splitlines()[2:] if x.split()]
        return ls[0], {x[0]: x[1:] for x in ls[1:]}


def gatilhos(b):
    """[gatilhos de estado, gatilhos de resposta] na ordem do .dlg"""
    _, _, _, _, oe, ne, ot, nt = struct.unpack_from("<8I", b, 8)
    return [[b[a:a + n].decode("latin1") for a, n in (struct.unpack_from("<II", b, o + 8 * i) for i in range(q))] for o, q in ((oe, ne), (ot, nt))]


def pericias(original):
    cab, custo = original.tabela("SKILCOST")
    _, pontos = original.tabela("SKILLPTS")
    cs, sk = original.tabela("SKILLS")
    base = dict(zip(cab, map(int, next(iter(pontos.values()))), strict=False))
    bonus = {p: {c: int(x) for c, x in zip(cs[4:], v[4:], strict=False) if x != "0"} for p, v in sk.items()}
    return base, {p: {c: int(x) for c, x in zip(cab, v, strict=False)} for p, v in custo.items()}, bonus, {p: v[3] == "1" for p, v in sk.items()}


def falas(original, jogo):
    """({pericia: Counter(o que entrou no lugar)}, {pericia: {(conversa, limiar)}}, [conversa sem par], sobra de CheckSkill)"""
    ov = {p.name.upper(): p for p in (Path(jogo) / "override").iterdir() if p.suffix.lower() == ".dlg"}
    troca, onde, sem, sobra = defaultdict(Counter), defaultdict(set), [], []
    for n, t in sorted(original.r):
        if t != DLG:
            continue
        b = original.ler(n, t)
        if not b or b"heckskill" not in b.lower():
            continue
        novo = ov.get(n + ".DLG")
        depois = gatilhos(novo.read_bytes()) if novo else None
        if depois and any("checkskill" in x.lower() for lado in depois for x in lado):
            sobra.append(n)
        for i, lado in enumerate(gatilhos(b)):
            par = depois[i] if depois and len(depois[i]) == len(lado) else None
            for j, x in enumerate(lado):
                for g, _, valor, p in SKILL.findall(x):
                    if p.isdigit():
                        valor, p = p, valor.strip()
                    p = NOMES.get(p.upper(), p.upper())
                    onde[p].add((n, f"{'não ' * g.startswith('!')}{g.lstrip('!')[10:].upper() or '='} {valor.strip()}"))
                    troca[p][" + ".join(dict.fromkeys(s.upper() for s in STAT.findall(par[j]))) or "outro requisito (classe)" if par else "não casada"] += 1
        if not novo:
            sem.append(n)
    return troca, onde, sem, sobra


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path, nargs="?", default=Path.home() / "Jogos/_prova-final-pclx")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    o = Original(IWD2)
    base, custo, bonus, livre = pericias(o)
    troca, onde, sem, sobra = falas(o, a.jogo)
    out = ["Pontos por nível: " + ", ".join(f"{CLASSES[c]} {n}" for c, n in base.items()), "",
           "| Perícia | Sem treino | De classe para | Proibida para | Bônus de raça e divindade | Conversas | Falas | No EET virou |", "|---|---|---|---|---|---|---|---|"]
    for p, cs in custo.items():
        de = [CLASSES[c] for c, n in cs.items() if n == 1]
        nao = [CLASSES[c] for c, n in cs.items() if n == 0]
        out.append(f"| {p} | {'sim' if livre[p] else 'não'} | {', '.join(de)} | {'todas as outras' if nao else '-'} | {', '.join(f'{c} +{n}' for c, n in bonus[p].items()) or '-'} | "
                   f"{len({n for n, _ in onde[p]})} | {sum(troca[p].values())} | {', '.join(f'{k} {n}' for k, n in troca[p].most_common()) or '-'} |")
    out += ["", f"{sum(sum(c.values()) for c in troca.values())} falas com perícia em {len({n for v in onde.values() for n, _ in v})} conversas do original; sem conversa de mesmo nome no jogo: {', '.join(sem) or 'nenhuma'}; "
            f"ainda com CheckSkill no jogo: {', '.join(sobra) or 'nenhuma'}", "", "## Limiar de cada fala no original (GT 7 = 8 ou mais)", ""]
    for p, v in sorted(onde.items()):
        por = defaultdict(list)
        for n, lim in sorted(v):
            por[n].append(lim)
        out.append(f"- **{p}**: " + "; ".join(f"{n} ({', '.join(x)})" for n, x in por.items()))
    print("\n".join(out[:22]))
    if a.md:
        a.md.write_text("# As 16 perícias do Icewind Dale 2, do arquivo original (gerado por pericias_iwd2.py)\n\n" + "\n".join(out) + "\n", encoding="utf-8")
    return int(bool(sobra))


if __name__ == "__main__":
    sys.exit(main())
