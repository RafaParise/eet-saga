#!/usr/bin/env python3
"""corpos_armas.py JOGO [--md ARQ] - que boneco de arma cada item leva na mao e quais armas diferentes parecem a mesma (P120).

O item aponta duas letras (ITM 0x22); o motor junta com a altura do corpo (WQL + letras + movimento). Compara o CONTEUDO dos bonecos
e conta quantos icones diferentes dividem o mesmo. Saida 0 = todo icone de arma com boneco so dele; 1 = ha repetido. So le.
"""
import argparse
import hashlib
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_aparencias as g  # noqa: E402

ITM = 0x3ED
TIPOS = {15: "arco", 16: "adaga", 17: "maça", 18: "funda", 19: "espada curta", 20: "espada longa, bastarda, katana", 21: "martelo", 22: "estrela da manhã",
         23: "mangual", 24: "arma de arremesso", 25: "machado", 26: "cajado", 27: "besta", 29: "lança", 30: "alabarda", 44: "clava", 57: "espada grande", 69: "ninjato, wakizashi"}


def do_item(b):
    """(tipo, letras do boneco, icone) de um ITM"""
    return struct.unpack_from("<H", b, 0x1C)[0], b[0x22:0x24].decode("latin1").strip("\0 ").upper(), b[0x3A:0x42].split(b"\0")[0].decode("latin1").upper()


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo")
    a.add_argument("--md")
    a = a.parse_args()
    f = g.Fonte(a.jogo)
    nomes = {n for n, t in f.k.r if t == ITM} | {n[:-4] for n in f.k.ov if n.endswith(".ITM")}
    icones, tipos, itens = defaultdict(set), defaultdict(Counter), Counter()
    for n in sorted(nomes):
        b = f.k.pega(n, ITM)
        if len(b) < 0x72 or struct.unpack_from("<H", b, 0x1C)[0] not in TIPOS:
            continue
        t, letras, icone = do_item(b)
        if letras and icone and struct.unpack_from("<I", b, 0x18)[0] & 4:  # so o que se larga: arma de monstro nao tem icone de verdade
            icones[letras].add(icone)
            tipos[letras][TIPOS[t]] += 1
            itens[letras] += 1
    bams = {n for n, t in f.k.r if t == g.BAM} | {n[:-4] for n in f.k.ov if n.endswith(".BAM")}
    cont = {}
    for x in icones:
        q = sorted(n for n in bams if n.startswith("WQL" + x) and not n.endswith("INV"))
        cont[x] = hashlib.sha1(b"".join(f.k.pega(n, g.BAM) for n in q)).hexdigest()[:10] if q else "sem boneco"
    linhas = ["| Boneco | Tipos de arma que o usam | Itens | Ícones diferentes | Mesmo conteúdo que |", "|---|---|---|---|---|"]
    for x in sorted(icones, key=lambda x: -len(icones[x])):
        iguais = " ".join(y for y in sorted(cont) if y != x and cont[y] == cont[x] and cont[x] != "sem boneco") or ("(sem boneco)" if cont[x] == "sem boneco" else "-")
        linhas.append(f"| {x} | {', '.join(f'{k} {v}' for k, v in tipos[x].most_common())} | {itens[x]} | {len(icones[x])} | {iguais} |")
    print("\n".join(linhas))
    tot = sum(map(len, icones.values()))
    print(f"\n{sum(itens.values())} armas, {tot} pares de icone e boneco, {len(set(cont.values()) - {'sem boneco'})} bonecos diferentes")
    if a.md:
        Path(a.md).write_text("\n".join(linhas) + "\n")
    return int(any(len(v) > 1 for v in icones.values()))


if __name__ == "__main__":
    sys.exit(main())
