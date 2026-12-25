#!/usr/bin/env python3
"""consertar_shaders.py - tela preta no Linux: o LightingPack grava `const lowp float a7kelvin = 6500;` (inteiro em float).

O GLSL 1.10 nao converte inteiro em float: o Mesa recusa o shader e o jogo roda todo preto. Aqui 6500 vira 6500.0.
Uso:
  python3 ferramentas/consertar_shaders.py PASTA_DO_JOGO              so mostra (saida 1 se houver o que consertar)
  python3 ferramentas/consertar_shaders.py PASTA_DO_JOGO --aplicar    conserta; o original fica em PASTA/.shaders-antes
  python3 ferramentas/consertar_shaders.py PASTA_DO_JOGO --desfazer   devolve os originais
"""
import argparse
import os
import re
import shutil
import sys
from pathlib import Path

INTEIRO = re.compile(rb"^(\s*const\s+(?:(?:lowp|mediump|highp)\s+)?float\s+\w+\s*=\s*-?\d+)(\s*;)", re.M)
GUARDA = ".shaders-antes"


def consertar(dados):
    return INTEIRO.sub(rb"\1.0\2", dados)


def shaders(jogo):
    return sorted(p for p in (jogo / "override").iterdir() if p.suffix.lower() == ".glsl")


def gravar(destino, dados):
    # arquivo novo e troca: nunca escreve por cima de um arquivo que outra copia do jogo divida por hardlink
    novo = destino.with_name(destino.name + ".novo")
    novo.write_bytes(dados)
    shutil.copymode(destino, novo)
    os.replace(novo, destino)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Conserta os shaders que o Mesa recusa")
    ap.add_argument("jogo", type=Path)
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--aplicar", action="store_true")
    modo.add_argument("--desfazer", action="store_true")
    a = ap.parse_args(argv)
    if not (a.jogo / "override").is_dir():
        print(f"nao achei {a.jogo}/override")
        return 2
    guarda = a.jogo / GUARDA
    if a.desfazer:
        feitos = 0
        for p in shaders(a.jogo):
            if (guarda / p.name).is_file():
                gravar(p, (guarda / p.name).read_bytes())
                feitos += 1
        print(f"{feitos} shader(s) devolvido(s)")
        return 0
    ruins = [p for p in shaders(a.jogo) if consertar(p.read_bytes()) != p.read_bytes()]
    for p in ruins:
        if a.aplicar:
            guarda.mkdir(exist_ok=True)
            shutil.copy2(p, guarda / p.name)
            gravar(p, consertar(p.read_bytes()))
        print(("consertado: " if a.aplicar else "a consertar: ") + p.name)
    print(f"{len(ruins)} shader(s) com inteiro em float" + ("" if a.aplicar or not ruins else "; rode com --aplicar"))
    return 1 if ruins and not a.aplicar else 0


if __name__ == "__main__":
    sys.exit(main())
