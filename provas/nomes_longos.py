#!/usr/bin/env python3
"""nomes_longos.py - variavel que o jogo nunca acha por ter nome comprido demais (univo-core, 26/12/2026). So leitura.

Lido no executavel: CVariableHash::AddKey guarda o nome cortado em 32 letras (strncpy 0x20) e FindKey compara o nome INTEIRO (strcmp).
Com 33 letras ou mais o jogo grava e nunca mais acha: a leitura da sempre 0. Dead("x") vira SPRITE_IS_DEADx, entao x so pode ter 18. Espaco nao conta: as duas o tiram.
Uso: python3 nomes_longos.py JOGO      Saida 0 = nenhum fora dos conhecidos; 1 = ha nome novo; 2 = nao leu nada
"""
import collections
import re
import sys
from pathlib import Path

LIMITE = 32
MORTO = len("SPRITE_IS_DEAD")
AREA = r"GLOBAL|LOCALS|MYAREA|[A-Z]{2}[0-9]{4}"
# o guarda da prisao marca a variavel e, na acao seguinte, se destroi: nunca volta a ler
CONHECIDOS = {("INITRG13", "O#UBHAERDALISDESTROYEDGUARDAR0506")}


def do_roteiro(texto, morto=81):
    """(nomes de variavel, nomes de Dead) de um .bcs: a area vem colada na frente do nome; em gatilho de item ou magia tambem ha texto, sem area"""
    nomes = [m[2] for m in re.finditer(rf'"({AREA})([^"\n]+)"', texto, re.I)]
    mortos = [m[2] for m in re.finditer(r'TR\r?\n(\d+) [^"]*"([^"\n]*)"', texto) if int(m[1]) & 0xBFFF == morto]
    return nomes, mortos


def da_conversa(texto):
    """o mesmo num .dlg, onde o gatilho e texto: Global("nome","GLOBAL",1)"""
    return re.findall(rf'"([^"\n]+)"\s*,\s*"(?:{AREA})"', texto, re.I), re.findall(r'\bDead\(\s*"([^"\n]+)"', texto, re.I)


def longos(nomes, mortos):
    """as duas funcoes do motor tiram os espacos antes de medir e comparar"""
    return sorted({n for lista, teto in ((nomes, LIMITE), (mortos, LIMITE - MORTO)) for n in lista if len(n.replace(" ", "")) > teto})


def main(argv=None):
    a = argv or sys.argv[1:]
    if len(a) != 1:
        sys.exit(__doc__)
    sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
    import chave_jogo
    k = chave_jogo.K(a[0])
    k.EXT = {**k.EXT, 0x3EF: "bcs"}
    ids = {m[2].lower(): int(m[1], 0) & 0xBFFF for m in re.finditer(r"^\s*(0x[0-9a-f]+|\d+)\s+(\w+)\(", k.pega("TRIGGER", 0x3F0).decode("latin1"), re.I | re.M)}
    vistos, achados, lidos = 0, collections.defaultdict(list), 0
    for ext, t, ler in (("bcs", 0x3EF, lambda s: do_roteiro(s, ids["dead"])), ("dlg", 0x3F3, da_conversa)):
        for n in sorted({x[:-4] for x in k.ov if x.endswith("." + ext.upper())} | {x for x, y in k.r if y == t}):
            nomes, mortos = ler(k.pega(n, t).decode("latin1"))
            lidos += 1
            vistos += len(nomes) + len(mortos)
            for x in longos(nomes, mortos):
                achados[x].append(n)
    novos = 0
    for x, onde in sorted(achados.items()):
        velho = all((o.upper(), x.upper()) in CONHECIDOS for o in onde)
        novos += not velho
        print(f"{'conhecido' if velho else 'NOVO'} {len(x)} letras: {x} em {', '.join(onde[:6])}")
    print(f"{lidos} arquivos, {vistos} nomes lidos, {len(achados)} compridos, {novos} novos")
    return 2 if not vistos else 1 if novos else 0


if __name__ == "__main__":
    sys.exit(main())
