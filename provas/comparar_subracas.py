#!/usr/bin/env python3
"""comparar_subracas.py - P84 da EET: atributos das 9 sub-racas do IWD2 no jogo dele (raca + sub-raca) contra as tabelas do Icewind Dale 2 (so le).

  python3 comparar_subracas.py JOGO [PASTA_DO_IWD2]     saida 0 = tudo na escala combinada; 1 = ha diferenca (sai na lista)

Escala combinada (Rafael, 24/12/2026): a do AD&D 2, metade da do IWD2 (+2 la = +1 aqui).
"""
import struct
import sys
import tempfile
from pathlib import Path

EET = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)"
ORDEM = ("For", "Des", "Con", "Int", "Sab", "Car")
OPCODE = {44: 0, 15: 1, 10: 2, 19: 3, 49: 4, 6: 5}
# magia: (nome, raca no jogo dele, linha do ABRACEAD do IWD2)
SUB = {"SR_AASIM": ("aasimar", "HUMAN", "HUMAN_AASIMAR"), "SR_TIEFL": ("tiefling", "HUMAN", "HUMAN_TIEFLING"), "SR_DROW": ("drow", "ELF", "ELF_DROW"),
       "SR_EWILD": ("elfo selvagem", "ELF", "ELF_WILD"), "SR_DWGLD": ("anão dourado", "DWARF", "DWARF_GOLD"), "SR_DUERG": ("duergar", "DWARF", "DWARF_GRAY"),
       "SR_HLSTR": ("halfling coração-forte", "HALFLING", "HALFLING_STRONGHEART"), "SR_HLGHO": ("halfling fantasma", "HALFLING", "HALFLING_GHOSTWISE"),
       "SR_SVIRF": ("gnomo das profundezas", "GNOME", "GNOME_DEEP")}


def tabela(texto):
    """{linha: [6 numeros]} de um ABRACEAD"""
    saida = {}
    for linha in texto.splitlines():
        p = linha.split()
        if len(p) == 7 and all(x.lstrip("-").isdigit() for x in p[1:]):
            saida[p[0]] = [int(x) for x in p[1:]]
    return saida


def da_magia(d):
    """soma dos atributos que a magia muda; o -1 condicional do Carisma (nao baixa de 3) conta como aplicado"""
    soma = [0] * 6
    o, = struct.unpack_from("<I", d, 0x6A)
    for i in range(o, len(d) - 47, 48):
        op, valor, modo = struct.unpack_from("<Hxxii", d, i)
        if op in OPCODE and modo == 0:
            soma[OPCODE[op]] += valor
    return soma


def comparar(base, sub, iwd2):
    """(total no jogo dele, metade do IWD2, [diferencas])"""
    total = [a + b for a, b in zip(base, sub)]
    alvo = [int(x / 2) for x in iwd2]
    return total, alvo, [f"{ORDEM[i]} {total[i]:+d}, seria {alvo[i]:+d}" for i in range(6) if total[i] != alvo[i]]


def leitor(pasta):
    """leitor da EET; o IWD2 tem CHITIN.KEY e Override em maiuscula, entao le por atalhos numa pasta temporaria"""
    sys.path.insert(0, str(EET / "ferramentas"))
    from chave_jogo import K
    t = tempfile.TemporaryDirectory()
    for p in Path(pasta).iterdir():
        n = p.name.lower() if p.name.lower() in ("chitin.key", "override") else p.name
        (Path(t.name) / n).symlink_to(p.resolve())
    k = K(t.name)
    k.pasta_temporaria = t
    return k


def escreve(v):
    return ", ".join(f"{n} {x:+d}" for n, x in zip(ORDEM, v) if x) or "nada"


def main(argv=None):
    a = argv or sys.argv[1:]
    if not a:
        print(__doc__)
        return 2
    dele, la = leitor(a[0]), leitor(a[1] if len(a) > 1 else EET / "Icewind Dale 2")
    base, iwd2 = (tabela(j.pega("ABRACEAD", 0x3F4).decode("latin1")) for j in (dele, la))
    ruins = 0
    print("| Sub-raça | Raça de base | A sub-raça soma | Total no jogo dele | IWD2 pela metade | Diferença |\n|---|---|---|---|---|---|")
    for magia, (nome, raca, linha) in SUB.items():
        soma = da_magia(dele.pega(magia, 0x3EE))
        total, alvo, dif = comparar(base[raca], soma, iwd2[linha])
        ruins += bool(dif)
        print(f"| {nome} | {escreve(base[raca])} | {escreve(soma)} | {escreve(total)} | {escreve(alvo)} | {'; '.join(dif) or 'nenhuma'} |")
    print(f"\n{len(SUB)} sub-raças, {ruins} com diferença")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
