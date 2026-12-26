#!/usr/bin/env python3
"""consertos_perdidos.py - conserto que o BG1 ja tinha e a juncao com o BG2 perdeu (P174; univo-core, 26/12/2026). So leitura.

O EE Fixpack conserta o BG1 antes da juncao. Quando o nome do arquivo tambem existe no BG2 e o BG2 nao tinha nada para trocar nele, a saga fica com o arquivo VELHO do BG2.
Aqui: arquivo que esta no override do BG1 (consertado), que nao esta no override da saga, que a saga tem no BIF e cujo conteudo e outro.
Isto NAO diz que levar e certo: o BG2 pode querer o dele (ex.: item que mudou de regra). Cada um se le antes; o quadro e o P174.
Uso: python3 consertos_perdidos.py BG1 SAGA [--tipo bcs itm] [--copiar PASTA]    Saida 0 = nenhum; 1 = ha perdidos; 2 = nao leu nada
"""
import argparse
import sys
from pathlib import Path

import mapas_inteiros

TIPOS = {"are": 0x3F2, "bcs": 0x3EF, "cre": 0x3F1, "dlg": 0x3F3, "eff": 0x3F8, "itm": 0x3ED, "spl": 0x3EE, "sto": 0x3F6, "2da": 0x3F4, "ids": 0x3F0,
         "pro": 0x3FD, "vvc": 0x3FB, "vef": 0x3FC, "ini": 0x802, "bam": 0x3E8}


def perdidos(consertados, na_saga, ler, existe):
    """consertados: {nome.ext: bytes} do override do BG1; na_saga: nomes do override da saga -> [(ext, nome)]"""
    out = []
    for arq, dado in sorted(consertados.items()):
        nome, _, ext = arq.rpartition(".")
        if ext in TIPOS and arq not in na_saga and existe(nome, ext) and dado() != ler(nome, ext):
            out.append((ext, nome))
    return sorted(out)


def voltaram(listados, override, ler_bif, existe_bif):
    """dos arquivos que o pacote gravou no jogo da saga: (quantos vistos, [sumiu do override], [igual ao original do BIF])"""
    vistos, sem, iguais = 0, [], []
    for arq in sorted(set(listados)):
        nome, _, ext = arq.rpartition(".")
        if ext not in TIPOS:
            continue
        vistos += 1
        if arq not in override:
            sem.append(arq)
        elif existe_bif(nome, ext) and override[arq].read_bytes() == ler_bif(nome, ext):
            iguais.append(arq)
    return vistos, sem, iguais


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bg1", type=Path)
    p.add_argument("saga", type=Path)
    p.add_argument("--tipo", nargs="*", choices=sorted(TIPOS))
    p.add_argument("--copiar", type=Path, help="leva os consertados para esta pasta de rascunho (arquivo de jogo: nunca no git)")
    a = p.parse_args(argv)
    mapas_inteiros.TIPOS.update(TIPOS)
    o1 = {x.name.lower(): x for x in (a.bg1 / "override").iterdir() if x.is_file()}
    ler, existe, _ = mapas_inteiros.leitor(a.saga)
    r = perdidos({n: x.read_bytes for n, x in o1.items()}, {x.name.lower() for x in (a.saga / "override").iterdir()}, ler, existe)
    r = [x for x in r if not a.tipo or x[0] in a.tipo]
    for ext in dict.fromkeys(e for e, _ in r):
        nomes = [n for e, n in r if e == ext]
        print(f"{ext} {len(nomes)}: {' '.join(nomes)}")
    lista = a.saga / "weidu_external/backup/eefixpack/0/UNINSTALL.0"
    if lista.is_file():
        over = {x.name.lower(): x for x in (a.saga / "override").iterdir()}
        gravou = [x.strip().split("/")[-1].lower() for x in lista.read_text(errors="replace").splitlines() if x.strip()]
        lb, eb, _ = mapas_inteiros.leitor(a.saga, override=False)
        n, sem, iguais = voltaram(gravou, over, lb, eb)
        print(f"BG2: {n} arquivos gravados pelo pacote, {len(sem)} sumiram, {len(iguais)} iguais ao original: {' '.join(x for x in iguais if not x.endswith('.bam')) or 'so icones'}")
    if a.copiar:
        a.copiar.mkdir(parents=True, exist_ok=True)
        for ext, n in r:
            (a.copiar / f"{n}.{ext}").write_bytes(o1[f"{n}.{ext}"].read_bytes())
    print(f"{len(r)} conserto(s) perdido(s), de {len(o1)} arquivos no override do BG1")
    return 2 if not o1 else 1 if r else 0


if __name__ == "__main__":
    sys.exit(main())
