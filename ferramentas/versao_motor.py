#!/usr/bin/env python3
"""versao_motor.py - lê a versão do motor Infinity Engine EE (ex.: 2.7.3.0) direto do executável de Linux (19/12/2026).

Por quê: o executável monta a versão na hora ("v%d.%d.%d.%d"), então ela não aparece no `strings`. Os números ficam em
variáveis globais do C++ (CChitin::m_nVersionMajor/Minor/Patch/Hotfix). Este script lê a tabela de símbolos do ELF e o valor
gravado de cada uma (variável em .bss vale 0). Só lê; não roda o jogo. Sem dependência: nada de nm/objdump.

Uso:  python3 versao_motor.py EXECUTAVEL [EXECUTAVEL ...]
      python3 versao_motor.py --achar PASTA     (acha BaldursGate, BaldursGateII, IcewindDale... dentro da pasta)
Saída 0 = leu tudo; 1 = algum arquivo não é ELF de 64 bits do motor EE.
O EET v15.0 pede a v2.7.3.0 no BG:EE e no BG2:EE (readme-EET.html, linhas 100 e 101).
"""
import os
import struct
import sys

CAMPOS = ("Major", "Minor", "Patch", "Hotfix")
NOMES = {"_ZN7CChitin%d%sE" % (len("m_nVersion" + c), "m_nVersion" + c): c for c in CAMPOS}
EXECUTAVEIS = ("BaldursGate", "BaldursGateII", "IcewindDale", "PlanescapeTorment")


def ler_versao(caminho):
    """Devolve 'M.m.p.h' ou levanta ValueError com o motivo."""
    with open(caminho, "rb") as f:
        d = f.read()
    if d[:4] != b"\x7fELF" or d[4] != 2 or d[5] != 1:
        raise ValueError("não é ELF de 64 bits little-endian (o .exe do Windows não serve aqui)")
    e_shoff, = struct.unpack_from("<Q", d, 0x28)
    e_shentsize, e_shnum = struct.unpack_from("<HH", d, 0x3A)
    secs = []
    for i in range(e_shnum):
        _nome, tipo, _fl, addr, off, size, link, _info, _al, entsize = struct.unpack_from(
            "<IIQQQQIIQQ", d, e_shoff + i * e_shentsize)
        secs.append((tipo, addr, off, size, link, entsize))
    valores = {}
    for tipo, _a, off, size, link, entsize in secs:
        if tipo != 2 or not entsize:  # SHT_SYMTAB
            continue
        stroff = secs[link][2]
        for j in range(size // entsize):
            st_name, _info, _other, shndx, value, _sz = struct.unpack_from("<IBBHQQ", d, off + j * entsize)
            fim = d.index(b"\0", stroff + st_name)
            nome = d[stroff + st_name:fim].decode("ascii", "replace")
            if nome in NOMES and 0 < shndx < len(secs):
                t, addr, soff, _s, _l, _e = secs[shndx]
                valores[NOMES[nome]] = 0 if t == 8 else struct.unpack_from("<i", d, soff + value - addr)[0]  # 8 = NOBITS
    if not all(c in valores for c in CAMPOS[:3]):
        raise ValueError("sem os símbolos CChitin::m_nVersion* (executável sem símbolos ou outro motor)")
    return ".".join(str(valores.get(c, 0)) for c in CAMPOS)


def achar(pasta):
    for raiz, _dirs, arqs in os.walk(pasta):
        for a in arqs:
            if a in EXECUTAVEIS:
                yield os.path.join(raiz, a)


def main(args):
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    alvos = list(achar(args[1])) if args[0] == "--achar" else args
    erro = 0
    for c in alvos:
        try:
            print("%-10s %s" % (ler_versao(c), c))
        except (OSError, ValueError, struct.error) as e:
            print("ERRO       %s: %s" % (c, e))
            erro = 1
    return erro


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
