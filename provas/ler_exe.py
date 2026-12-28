#!/usr/bin/env python3
"""ler_exe.py - o que o motor faz, lido no executável do jogo, que tem os nomes das funções: responde regra sem gastar partida (univo-core, 28/12/2026)

Uso: python3 ler_exe.py JOGO funcoes TEXTO        nomes de função que contêm TEXTO
     python3 ler_exe.py JOGO ver 'NOME(ARGS)'     a função desmontada, com o nome dos endereços soltos
     python3 ler_exe.py JOGO chama TEXTO          quem chama a função cujo nome contém TEXTO
Só lê o jogo. Guarda o desmonte (~100 MB) em ~/.cache/exe-regras. Saída 1 = nada achado.
"""
import re
import subprocess
import sys
from pathlib import Path

CACHE = Path.home() / ".cache/exe-regras"


def texto(exe, nome, *cmd):
    f = CACHE / f"{exe.stat().st_size}-{nome}"
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(subprocess.run([*cmd, str(exe)], check=True, capture_output=True).stdout)
    return f.read_text(errors="replace")


def simbolos(t):
    """{endereço: nome}"""
    return {int(m[1], 16): m[2] for m in re.finditer(r"^([0-9a-f]{8,16}) \w (.+)$", t, re.M)}


def ver(asm, nomes, funcao):
    i = asm.find(f"<{funcao}>:\n")
    if i < 0:
        return ""

    def troca(m):
        n = nomes.get(int(m[1], 16))
        return m[0] + (f"{{{n}}}" if n else "")
    return re.sub(r"\$?0x([0-9a-f]{6,7})\b", troca, asm[i:asm.find("\n\n", i)])


def chama(asm, alvo):
    achou, dentro = {}, ""
    for x in asm.splitlines():
        if x.endswith(">:"):
            dentro = x[x.index("<") + 1:-2]
        elif alvo in x and re.search(r"\b(call|jmp)\b", x) and alvo not in dentro:
            achou[dentro] = achou.get(dentro, 0) + 1
    return achou


def main(argv):
    if len(argv) != 3 or argv[1] not in ("funcoes", "ver", "chama"):
        print(__doc__)
        return 2
    exe, o_que, alvo = Path(argv[0]).expanduser() / "BaldursGateII", argv[1], argv[2]
    nomes = simbolos(texto(exe, "simbolos.txt", "nm", "-C"))
    if o_que == "funcoes":
        saida = "\n".join(sorted({n for n in nomes.values() if alvo.lower() in n.lower()}))
    else:
        asm = texto(exe, "tudo.s", "objdump", "-dC", "--no-show-raw-insn")
        saida = ver(asm, nomes, alvo) if o_que == "ver" else "\n".join(f"{n}x {f}" for f, n in chama(asm, alvo).items())
    print(saida or "nada achado")
    return 0 if saida else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
