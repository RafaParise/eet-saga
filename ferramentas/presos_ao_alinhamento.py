#!/usr/bin/env python3
"""presos_ao_alinhamento.py - P182 e P333: o que o motor recusa a quem muda de alinhamento, contado (so le; 29/12/2026)

Itens: os bits de alinhamento do campo de uso (0x1e do .itm): quem NAO usa. Entram so os que se acham no jogo (area, loja ou alguem carrega). Classes e kits: as linhas da alignmnt.2da com algum 0.
So o eixo bem e mal importa aqui: a conta de virtude nao muda ordem e caos. Uso: python3 presos_ao_alinhamento.py JOGO [--md docs/ALINHAMENTO-PRESO.md]      ~20 s; saida 0
"""
import argparse
import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lojas_itens import Leitor, levantar  # noqa: E402

BEM = {"mau": 1 << 1, "bom": 1 << 2, "neutro": 1 << 3}  # quem nao usa
TIPO = {0: "outros", 1: "amuleto", 2: "armadura", 3: "cinto", 4: "botas", 6: "elmo", 7: "elmo", 9: "poção", 10: "anel", 11: "pergaminho", 12: "escudo", 28: "braçadeira", 32: "manto", 41: "escudo", 47: "escudo", 49: "escudo", 53: "escudo",
        **{k: "arma" for k in (5, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 29, 30, 31, 44, 57, 69)}, 60: "armadura", **{k: "armadura" for k in range(61, 69)}, 72: "elmo", 73: "elmo"}


def vedado(uso):
    """os lados que nao usam; os tres = item de ninguem (monstro), nao conta"""
    v = frozenset(k for k, b in BEM.items() if uso & b)
    return v if len(v) < 3 else frozenset()


def itens(l):
    todos, _, onde = levantar(l)
    out = []
    for n in todos:
        d = l.ler(n, "itm")
        v = vedado(struct.unpack_from("<I", d, 0x1E)[0])
        if v and onde.get(n):
            nome = l.txt(struct.unpack_from("<i", d, 0xC)[0]) or l.txt(struct.unpack_from("<i", d, 8)[0])
            out.append((n, nome.replace("|", "/"), TIPO.get(struct.unpack_from("<H", d, 0x1C)[0], "outros"), v))
    return out


def classes(l):
    """{classe ou kit: lados do bem e do mal que ela aceita}, so as que recusam algum"""
    t = [x.split() for x in l.ler("alignmnt", "2da").decode("latin1").split("\n") if x.strip()][2:]
    out = {}
    for x in t[1:]:
        aceita = {c[-1] for c, v in zip(t[0], x[1:]) if v == "1"}
        if len(aceita) < 3:
            out[x[0]] = {{"G": "bom", "N": "neutro", "E": "mau"}[a] for a in aceita}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    its, cls = itens(l), classes(l)
    perde = {de + " que vira " + para: ([i for i in its if para in i[3] and de not in i[3]], sorted(c for c, v in cls.items() if de in v and para not in v)) for de in ("bom", "neutro", "mau") for para in ("bom", "neutro", "mau") if de != para}
    t = ["# O que fica preso ao alinhamento (P182 e P333)", "", "Gerado por `ferramentas/presos_ao_alinhamento.py`; não editar à mão. Só leitura do que a regra do jogo recusa; o que o motor faz com item JÁ vestido na hora da troca só a partida diz.", "",
         f"{len(its)} itens que se acham no jogo recusam algum lado; {len(cls)} classes e kits também.", "", "## O que cada troca custa", "", "| Troca | Itens que passam a ser recusados | Classes e kits que não aceitam o novo lado |", "|---|---|---|"]
    t += [f"| {k} | {len(i)} ({', '.join(f'{x} {n}' for x, n in collections.Counter(y[2] for y in i).most_common())}) | {len(c)}: {', '.join(c)} |" for k, (i, c) in perde.items()]
    t += ["", "## Os itens", "", "| Item | Nome | Tipo | Não usa |", "|---|---|---|---|"] + [f"| {n} | {nome} | {tipo} | {', '.join(sorted(v))} |" for n, nome, tipo, v in sorted(its, key=lambda x: (sorted(x[3]), x[2], x[0]))] + [""]
    if a.md:
        a.md.write_text("\n".join(t), encoding="utf-8")
    print("\n".join(t[4:15]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
