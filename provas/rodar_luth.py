#!/usr/bin/env python3
"""rodar_luth.py - um comando so: as 21 provas do Luth, as duas do P23 e a do fim de jogo no cais, em sequencia, pela fila da maquina (P22; pc-linux, 29/12/2026)

Roda so o que ainda nao deu 0 NESTA copia (nucleo_na_final.py guarda o resultado com a impressao dela), repete o que falhou e termina com "LUTH saida N".
Quem so passou na repeticao sai na lista: nao e certeza de defeito, e e onde olhar primeiro. As fotos continuam por olhar.
Uso: python3 rodar_luth.py COPIA [--voltas 2] [--lista]      ~2 h e meia do zero; nada em /tmp
  numa copia nova: python3 luth_na_copia.py ORIGEM COPIA --aplicar     antes, para instalar o mod
Saida 0 = todas em 0; 1 = alguma reprovou ate o fim; 2 = falta prova (mod fora da copia, partida que nao acabou, copia que mudou)
"""
import argparse
import json
import os
import sys
from pathlib import Path

import nucleo_na_final as n

ORDEM = ("cais", "cais-fim")  # a segunda parte do save que a primeira grava
VALES = ("vale-1", "vale-2")


def firme(copia):
    """o WeiDU regrava o weidu.conf ate quando so le (outra sessao olhando a copia): mesmo conteudo, a data volta a ser a primeira vista. Conteudo novo fica como esta e para a serie"""
    c, g = copia / "weidu.conf", n.SAIDAS / copia.name / "weidu-conf.txt"
    if not c.is_file():
        return
    texto, data = c.read_text(errors="replace"), c.stat().st_mtime_ns
    if not g.is_file():
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_text(json.dumps([texto, data]))
    t0, d0 = json.loads(g.read_text())
    if texto == t0 and data != d0:
        os.utime(c, ns=(d0, d0))


def digital(copia):
    firme(copia)
    return n.digital(copia)


def rodar(copia, nomes):
    """n.rodar conferindo a copia, depois de cada prova, pela mesma regra"""
    original = n.digital
    n.digital = lambda c: (firme(c), original(c))[1]
    try:
        n.rodar(copia, nomes)
    finally:
        n.digital = original


def grupo():
    luth = [k for k, v in n.PROVAS.items() if v[2]]
    return [*ORDEM, *(k for k in luth if k not in ORDEM), *VALES]


def faltam(copia, nomes):
    d = digital(copia)
    return [k for k in nomes if (n.guardado(copia, k).get("saida"), n.guardado(copia, k).get("digital")) != (0, d)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--voltas", type=int, default=2, help="quantas vezes passar pelo que nao deu 0")
    ap.add_argument("--lista", action="store_true", help="so diz o que falta nesta copia")
    a = ap.parse_args(argv)
    copia = a.copia.expanduser().resolve()
    if not copia.name.startswith("_prova") or not (copia / "override").is_dir():
        ap.error("so em copia _prova-* do jogo, nunca no instalado")
    todas, inicio = grupo(), digital(copia)
    falta = faltam(copia, todas)
    if a.lista:
        print(f"faltam {len(falta)} de {len(todas)}:", *falta)
        return int(bool(falta))
    repetidas = []
    for volta in range(a.voltas):
        if not falta or digital(copia) != inicio:
            break
        print(f"volta {volta + 1}: {len(falta)} de {len(todas)}:", *falta, flush=True)
        if volta:
            repetidas = list(falta)
        rodar(copia, falta)
        falta = faltam(copia, todas)
    if digital(copia) != inicio:
        print("a copia mudou no meio: nada disto vale para ela como esta agora")
        s = 2
    else:
        s = 1 if any(n.guardado(copia, k).get("saida") == 1 for k in falta) else 2 if falta else 0
    if so_na_segunda := [k for k in repetidas if k not in falta]:
        print("so passaram na repeticao, olhar o porque:", *so_na_segunda)
    if falta:
        print("nao deram 0:", *(f"{k} ({n.guardado(copia, k).get('saida', 'sem prova')})" for k in falta))
    print(f"LUTH saida {s}", flush=True)
    return s


if __name__ == "__main__":
    sys.exit(main())
