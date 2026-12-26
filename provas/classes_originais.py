#!/usr/bin/env python3
"""classes_originais.py - P206: toda dupla de classe e raca que os jogos originais deixam criar continua aberta na saga (univo-core, 26/12/2026)

Le a clsrcreq.2da de BG1, BG2 e IWD1 originais e a da saga (linha = classe, simples ou multipla; coluna = raca). Os kits sao de ferramentas/kits_saga.py.
Uso: python3 classes_originais.py JOGO [--jogos PASTA_COM_OS_ORIGINAIS]     saida 1 = dupla que o original abre e a saga fecha
"""
import argparse
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
sys.path.insert(0, str(EET / "ferramentas"))
ORIGINAIS = {"BG1": "Baldur's Gate Enhanced Edition", "BG2": "Baldur's Gate II Enhanced Edition", "IWD1": "Icewind Dale Enhanced Edition"}


def abertas(texto):
    """{(classe, raca)} da tabela. 1 = escolhe na criacao; 0 e 2 (so pela classe dupla) = nao"""
    ls = [x.split() for x in texto.splitlines()[2:] if x.strip()]
    return {(x[0].upper(), r.upper()) for x in ls[1:] for r, v in zip(ls[0], x[1:]) if v == "1"}


def faltas(origem, saga):
    """{dupla: [jogos que a abrem]} do que a saga fecha"""
    out = {}
    for j, ds in origem.items():
        for d in ds - saga:
            out.setdefault(d, []).append(j)
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--jogos", type=Path, default=EET)
    a = a.parse_args(argv)
    from lojas_itens import Leitor
    from origem_override import TIPOS, Jogo
    origem = {j: abertas(Jogo(a.jogos / p).conteudo("clsrcreq", TIPOS["2da"]).decode("latin-1")) for j, p in ORIGINAIS.items()}
    saga = abertas(Leitor(a.jogo).ler("clsrcreq", "2da").decode("latin-1"))
    if min(map(len, origem.values())) < 40:
        sys.exit("a tabela do original veio curta demais: nada foi conferido")
    f = faltas(origem, saga)
    print("; ".join(f"{j} {len({c for c, _ in d})} classes, {len(d)} duplas" for j, d in origem.items()), f"; na saga {len({c for c, _ in saga})} classes, {len(saga)} duplas; faltas {len(f)}")
    for (c, r), js in sorted(f.items()):
        print(f"  {c} de raca {r}: aberta em {', '.join(js)}")
    return int(bool(f))


if __name__ == "__main__":
    sys.exit(main())
