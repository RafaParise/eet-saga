#!/usr/bin/env python3
"""igualar_copia.py - deixa uma copia de prova igual ao jogo de agora sem criar outra (24/12/2026): troca so o que mudou, por reflink (nao gasta disco).

Uso: python3 ferramentas/igualar_copia.py JOGO COPIA [--aplicar]     sem --aplicar so conta. COPIA tem de se chamar _prova-final-*.
Arquivo que so existe na copia (sobra de prova) sai. Saida 0 = ok; 2 = recusou.
"""
import subprocess
import sys
from pathlib import Path


def arquivos(raiz):
    return {str(p.relative_to(raiz)): p for p in raiz.rglob("*") if p.is_file() or p.is_symlink()}


def diferencas(jogo, copia):
    """(a copiar, a tirar)"""
    a, b = arquivos(jogo), arquivos(copia)

    def igual(x, y):
        s, t = x.lstat(), y.lstat()
        return (s.st_size, s.st_mtime_ns) == (t.st_size, t.st_mtime_ns) and (x.name.lower() != "ui.menu" or x.read_bytes() == y.read_bytes())
    return sorted(n for n in a if n not in b or not igual(a[n], b[n])), sorted(set(b) - set(a))


def main(argv=None, reflink="always"):
    argv = sys.argv[1:] if argv is None else argv
    pastas = [Path(x).resolve() for x in argv if x != "--aplicar"]
    if len(pastas) != 2 or not all(p.is_dir() for p in pastas) or not pastas[1].name.startswith("_prova-final-") or pastas[0].name.startswith("_prova") or pastas[0] in pastas[1].parents:
        print(__doc__)
        return 2
    jogo, copia = pastas
    copiar, tirar = diferencas(jogo, copia)
    print(f"{copia.name}: {len(copiar)} a trocar, {len(tirar)} a tirar")
    if "--aplicar" in argv:
        for n in tirar:
            (copia / n).unlink()
        for n in copiar:
            (copia / n).parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["cp", "-a", "--remove-destination", f"--reflink={reflink}", str(jogo / n), str(copia / n)], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
