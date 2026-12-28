#!/usr/bin/env python3
"""estilos_do_livro.py JOGO - P313: a tabela dos estilos de luta e o texto de cada pericia de estilo dizem a mesma coisa, e a tabela e a do livro mais o que o jogo original ja dava (componente 2120).

O certo: docs/ARMAS-LIVROS.md, secao Estilos. Saida 0 = tabela, limite de pontos e textos certos; 1 = o que difere."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
# dano dir., dano esq., acerto dir., acerto esq., CA, CA projetil, velocidade, critico
CERTO = {"TWOHANDED-0": (0, 0, 0, 0, 0, 0, 0, 0), "TWOHANDED-1": (1, 0, 0, 0, 0, 0, -3, 1), "TWOHANDED-2": (1, 0, 0, 0, 0, 0, -4, 1),
         "SINGLEWEAPON-0": (0, 0, 0, 0, 0, 0, 0, 0), "SINGLEWEAPON-1": (0, 0, 0, 0, -1, 0, 0, 1), "SINGLEWEAPON-2": (0, 0, 0, 0, -2, 0, 0, 1),
         "SWORDANDSHIELD-0": (0, 0, 0, 0, 0, 0, 0, 0), "SWORDANDSHIELD-1": (0, 0, 0, 0, 0, -2, 0, 0), "SWORDANDSHIELD-2": (0, 0, 0, 0, 0, -4, 0, 0),
         "TWOWEAPON-0": (0, 0, 2, 4, 0, 0, 0, 0), "TWOWEAPON-1": (0, 0, 0, 2, 0, 0, 0, 0), "TWOWEAPON-2": (0, 0, 0, 0, 0, 0, 0, 0), "TWOWEAPON-3": (0, 0, 0, 0, 0, 0, 0, 0)}
# pericia: os numeros do texto, na ordem em que aparecem
TEXTO = {111: ["+1", "-3", "-4"], 112: ["-2", "-4"], 113: ["-1", "-2"], 114: ["-2", "-4", "-2"]}


def linhas(t):
    return [x.split() for x in t.splitlines()[2:] if x.split()]


def conferir(stylbonu, weapprof, txt):
    ruins = []
    tem = {p[0].upper(): tuple(int(x) for x in p[1:9]) for p in linhas(stylbonu)[1:]}
    ruins += [f"{k}: {tem.get(k)}, o certo e {v}" for k, v in CERTO.items() if tem.get(k) != v]
    achou = set()
    for p in linhas(weapprof)[1:]:
        if len(p) < 5 or not p[1].isdigit() or int(p[1]) not in TEXTO:
            continue
        n = int(p[1])
        achou.add(n)
        if max(int(x) for x in p[4:] if x.isdigit()) > 2:
            ruins.append(f"{p[0]}: aceita mais de 2 pontos")
        fala = re.findall(r"(?<!\w)[+-]\d+", txt(int(p[3])))
        if fala != TEXTO[n]:
            ruins.append(f"{p[0]}: o texto diz {fala}, o certo e {TEXTO[n]}")
    return ruins + [f"falta a pericia {n}" for n in TEXTO if n not in achou]


def main():
    from lojas_itens import Leitor
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    l = Leitor(Path(sys.argv[1]))
    ruins = conferir(*(l.ler(n, "2da").decode("latin1") for n in ("stylbonu", "weapprof")), l.txt)
    print(*ruins, f"{len(ruins)} erro(s)", sep="\n")
    return bool(ruins)


if __name__ == "__main__":
    sys.exit(main())
