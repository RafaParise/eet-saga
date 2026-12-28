#!/usr/bin/env python3
"""mesma_data.py ORIGINAL COPIA - devolve a data do original aos arquivos da COPIA que tem o mesmo conteudo e so mudaram de data (28/12/2026).

A impressao digital do provar_final.sh olha caminho, tamanho e data. Prova que troca um arquivo e o devolve deixa a data nova, e as provas seguintes vencem sem o jogo ter mudado.
So a data muda, e so quando os bytes sao iguais. Saida 0 = a copia ficou com os mesmos arquivos do original; 1 = ha arquivo diferente, faltando ou a mais (e diz qual).
"""
import filecmp
import os
import sys
from pathlib import Path


def arquivos(raiz):
    """{caminho: (tamanho, data)}; fora os que a impressao digital tambem ignora"""
    out = {}
    for pasta, _, nomes in os.walk(raiz):
        for n in nomes:
            f = Path(pasta) / n
            c = str(f.relative_to(raiz))
            if not n.lower().endswith(".log") and c != "override/ui.menu" and f.is_file() and not f.is_symlink():
                s = f.stat()
                out[c] = (s.st_size, s.st_mtime_ns)
    return out


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    if len(a) != 2 or not Path(a[1]).resolve().name.startswith("_prova"):
        print(__doc__)
        return 2
    de, para = Path(a[0]), Path(a[1])
    x, y = arquivos(de), arquivos(para)
    ruim, certos = [f"falta {c}" for c in x.keys() - y.keys()] + [f"a mais {c}" for c in y.keys() - x.keys()], 0
    for c in x.keys() & y.keys():
        if x[c] == y[c]:
            continue
        if x[c][0] == y[c][0] and filecmp.cmp(de / c, para / c, shallow=False):
            os.utime(para / c, ns=(x[c][1],) * 2)
            certos += 1
        else:
            ruim.append(f"DIFERENTE {c}")
    print(f"{certos} datas devolvidas; {len(ruim)} diferencas", *sorted(ruim)[:20], sep="\n  ")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
