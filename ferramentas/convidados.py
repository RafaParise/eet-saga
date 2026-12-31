#!/usr/bin/env python3
"""convidados.py - compila a biblioteca do 7o e do 8o da equipe (convidados/convidados.c) e diz se ela serve para um jogo.

Uso: python3 ferramentas/convidados.py compilar [DESTINO.so]     (padrao ~/.cache/eet-convidados/convidados.so; so recompila se o .c mudou)
     python3 ferramentas/convidados.py serve PASTA_DO_JOGO       saida 0 = o executavel e o que ela conhece; 1 = outro (ela fica parada e o jogo roda normal)
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

FONTE = Path(__file__).resolve().parent / "convidados" / "convidados.c"
SO = Path.home() / ".cache" / "eet-convidados" / "convidados.so"


def build_id(texto=None):
    """o BuildID escrito na fonte, em hexa"""
    linha = re.search(r"ID\[20\] = \{(.*?)\}", texto or FONTE.read_text(encoding="utf-8")).group(1)
    return bytes(int(x, 16) for x in linha.split(","))


def serve(pasta):
    exe = Path(pasta) / "BaldursGateII"
    if not exe.is_file():
        return False
    with exe.open("rb") as f:  # a nota do BuildID mora no comeco do ELF
        return b"GNU\0" + build_id() in f.read(1 << 16)


def compilar(destino=SO, fonte=FONTE):
    """o caminho da biblioteca pronta, ou None sem compilador"""
    destino = Path(destino)
    if destino.is_file() and destino.stat().st_mtime >= fonte.stat().st_mtime:
        return destino
    gcc = shutil.which("gcc", path="/usr/bin") or shutil.which("gcc")
    if not gcc:
        return destino if destino.is_file() else None
    destino.parent.mkdir(parents=True, exist_ok=True)
    novo = destino.with_suffix(f".{os.getpid()}.novo")  # um por processo: dois compilando ao mesmo tempo dividiam o mesmo arquivo, e o segundo caia (31/12)
    subprocess.run([gcc, "-O2", "-fPIC", "-shared", "-Wall", "-Wextra", "-Werror", "-o", str(novo), str(fonte)], check=True)
    novo.replace(destino)  # de uma vez: jogo aberto continua com a antiga
    return destino


def main(a):
    if a[:1] == ["compilar"] and len(a) <= 2:
        so = compilar(*a[1:])
        print(so or "sem gcc")
        return int(so is None)
    if a[:1] == ["serve"] and len(a) == 2:
        ok = serve(a[1])
        print("serve" if ok else "outro executavel: a biblioteca fica parada")
        return int(not ok)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
