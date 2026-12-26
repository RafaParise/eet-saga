#!/usr/bin/env python3
"""O que vai junto com um programa desta pasta, para a entrega não chegar pela metade (EET, 26/12/2026).

  dependencias.py PROGRAMA.py [...] [--destino PASTA]

Segue os `import` até o fim e acha os arquivos daqui citados pelo nome (.json, .tph). Com --destino, procura cada um
lá dentro e sai 1 se faltar algum."""
import argparse
import ast
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
DADOS = (".json", ".tph", ".lua", ".sh")


def dependencias(programa, pasta=AQUI):
    """Nomes de arquivo da pasta de que o programa precisa, sem ele mesmo."""
    pasta, vistos, fila = Path(pasta), set(), [Path(programa).name]
    while fila:
        nome = fila.pop()
        if nome in vistos:
            continue
        vistos.add(nome)
        if not nome.endswith(".py"):
            continue
        for n in ast.walk(ast.parse((pasta / nome).read_text(encoding="utf-8"))):
            if isinstance(n, ast.Import):
                achados = [a.name.split(".")[0] + ".py" for a in n.names]
            elif isinstance(n, ast.ImportFrom):
                achados = [(n.module or "").split(".")[0] + ".py"]
            elif isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.endswith(DADOS):
                achados = [n.value.rsplit("/", 1)[-1]]
            else:
                continue
            fila += [a for a in achados if (pasta / a).is_file()]
    return sorted(vistos - {Path(programa).name})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("programas", nargs="+")
    ap.add_argument("--destino", type=Path)
    a = ap.parse_args(argv)
    la = {p.name for p in a.destino.rglob("*") if p.is_file()} if a.destino else None
    faltam = 0
    for p in a.programas:
        if not (AQUI / Path(p).name).is_file():
            ap.error(f"não existe nesta pasta: {p}")
        print(f"{Path(p).name} precisa de:")
        for d in dependencias(p) or ["(nada daqui)"]:
            falta = la is not None and not d.startswith("(") and d not in la
            faltam += falta
            print(f"  {d}{'  FALTA no destino' if falta else ''}")
    return 1 if faltam else 0


if __name__ == "__main__":
    sys.exit(main())
