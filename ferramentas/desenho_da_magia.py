#!/usr/bin/env python3
"""desenho_da_magia.py - P344: o desenho de cada magia na saga (projetil, efeito em quem recebe) ao lado do da mesma magia no Icewind Dale EE (so le).

O par e pelo nome em portugues, nas magias de mago e sacerdote (spwi, sppr). "falta" = arquivo do Icewind Dale que a saga ainda nao tem.
Uso: python3 ferramentas/desenho_da_magia.py JOGO [--tabela ARQUIVO.md]
"""
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import elemento_da_magia as m  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

IWD = Path(__file__).resolve().parent.parent / "Icewind Dale Enhanced Edition"
DESENHA = {141: "toque", 215: "efeito", 315: "efeito", 338: "efeito"}  # 141 = brilho ao acertar, por numero; os outros = .vvc ou .bam pelo nome


def desenho(l, leitura, nome):
    """(projetil, {o que desenha em quem recebe}) da ultima habilidade"""
    hs = m.cabecas(l.ler(nome, "spl"))
    if not hs:
        return None
    projetil, efs = hs[-1]
    out = set()
    for e in efs:
        if len(e) == 48 and (op := struct.unpack_from("<H", e)[0]) in DESENHA:
            out.add(f"toque {struct.unpack_from('<I', e, 8)[0]}" if op == 141 else m.recurso(e))
    return leitura.pro.get(projetil, "nenhum" if projetil <= 1 else str(projetil)), frozenset(out - {""})


def titulo(l, n):
    r = struct.unpack_from("<i", l.ler(n, "spl"), 8)[0]
    return m.limpo(l.txt(r) or "") if r > 0 else ""


def magias(l):
    return [n for n in sorted(l.nomes("spl")) if re.fullmatch(r"sp(wi|pr)[1-9]\d\d", n) and len(l.ler(n, "spl")) >= 0x72]


def comparar(a, i):
    """[(titulo, magia, no Icewind Dale, situacao, desenho daqui, desenho de la, arquivos que faltam)]"""
    ra, ri, la = m.Leitura(a), m.Leitura(i), {}
    for n in magias(i):
        if titulo(i, n):
            la.setdefault(titulo(i, n).lower(), n)
    out = []
    for n in magias(a):
        t = titulo(a, n)
        if not t:
            continue
        # o mesmo arquivo vale mais que o primeiro de mesmo nome
        par = n if n in la.values() and titulo(i, n).lower() == t.lower() else la.get(t.lower())
        aqui = desenho(a, ra, n)
        if not par:
            out.append((t, n, "", "sem par", aqui, None, []))
            continue
        ali = desenho(i, ri, par)
        falta = [] if not ali else [x for x in sorted(ali[1]) if not x.startswith("toque") and not (a.ler(x, "vvc") or a.ler(x, "bam"))]
        out.append((t, n, par, "igual" if aqui == ali else "diferente", aqui, ali, falta))
    return out


def diz(d):
    return "" if not d else f"{d[0]}; {', '.join(sorted(d[1])) or 'nada em quem recebe'}"


def main():
    linhas = comparar(Leitor(Path(sys.argv[1])), Leitor(IWD))
    c = collections.Counter(x[3] for x in linhas)
    print(len(linhas), "magias;", dict(c), "; arquivos do Icewind Dale que faltam:", len({f for x in linhas for f in x[6]}))
    if len(sys.argv) == 4 and sys.argv[2] == "--tabela":
        Path(sys.argv[3]).write_text("# Desenho de cada magia: a saga e o Icewind Dale (P344)\n\nGerado por `ferramentas/desenho_da_magia.py`; não editar à mão. Projétil; depois o que se desenha em quem recebe.\n\n"
                                     "**Regra do componente 2340** (folhas olhadas em 29/12/2026): só se troca clarão, que dura até 6 s; o desenho que dura com a magia fica. O específico do Icewind Dale toma o lugar do nosso. O genérico dele, um por escola, toma o lugar do brilho por número; a figura própria da saga (o olho, as asas, a pedra) fica, e o genérico vai junto. Alvo, salvaguarda e chance são os de antes. Projétil: raio, alvos, velocidade e repetições são os nossos, e só a figura vem do Icewind Dale. Figura de área com outro raio entra redimensionada pela razão dos raios, nunca abaixo de 35% (senão não se vê); a coluna de luz do Raio de Sol fica do tamanho dela.\n\n**O que fica como está, e por quê:** tipo de projétil diferente (o dele atinge uma área e o nosso uma pessoa, ou o contrário: trocar mudaria quem é atingido), como em parte dos Dissipar Magia de criatura, na Cadeia de Raios e em Abençoar de item; círculo contra cone (Jato de Cores de criatura, Lança de Ruptura); explosão feita por outro projétil; figura de raio 256 numa área de 2000 (Visão Verdadeira de criatura). Os raios do observador ficam com a figura do observador, porque o Escudo do Observador os reflete pelo número. Flecha de Fogo e Pedra Mágica já têm a mesma figura: só o som ou a marca mudam. Na Nuvem Incendiária vêm as peças e a figura, sem o segundo projétil dela. A lista por par sai em `desenhos_do_iwd.py conferir`.\n\n"
                                     "| Magia | Arquivo | No IWD | Situação | Na saga | No Icewind Dale | Falta |\n|---|---|---|---|---|---|---|\n"
                                     + "".join(f"| {t} | {n} | {p} | {s} | {diz(a)} | {diz(b)} | {', '.join(f)} |\n" for t, n, p, s, a, b, f in sorted(linhas)), encoding="utf-8")


if __name__ == "__main__":
    main()
