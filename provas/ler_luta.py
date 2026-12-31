#!/usr/bin/env python3
"""ler_luta.py PASTA_DA_LUTA... [--antes PASTA...]: placar de cada luta (dano nos chefes, quem caiu e por quem, magias) e, com --antes, o veredito.

Só lê o jogo.log. As quatro funções foram escritas pelo Univo do celular e do notebook em 31/12/2026 (treinos 20261231-155503, -155547, -155521
e -155650), cada uma com teste, e revistas aqui; os textos do jogo entram por parâmetro. Substitui o quem_mata.py, que vivia fora do git.
Saída: 0 leu tudo; 2 = pasta sem jogo.log ou sem nenhuma linha de luta.
"""
import pathlib
import re
import sys
from statistics import median

EQUIPE = ("Clerigo", "Guerreiro", "Patrulheiro", "Paladino", "Mago 1", "Mago 2")
CHEFES = ("Diarmid", "Tazok", "Semaj", "Angelo", "Sarevok")
MAGIAS = ("Fender", "Visão Verdadeira", "Teia")
LEVA = r"^Sofreu? (\d+) de dano .+? de ([^(\n]+)"
CAUSA = r"^(.+?) causou (\d+) de dano em ([^(\n]+)"
QUEDA = "Morreu"


def diario(linhas):
    """(tempo, nome, texto) de cada linha do diário; o registro marca 2 s a cada UVREF luta"""
    tempo = 0
    for linha in linhas:
        if "UVREF luta" in linha:
            tempo += 2
        if "DIARIO " in linha:
            nome, sep, texto = linha.split("DIARIO ", 1)[1].partition(": ")
            if sep:
                yield tempo, nome, texto.rstrip()


def quem_caiu(linhas, equipe=EQUIPE, dano=LEVA, queda=QUEDA):
    r, ultimo = {n: {"dano": 0, "caiu": None, "por": None} for n in equipe}, {}
    for tempo, nome, texto in diario(linhas):
        if nome not in r or r[nome]["caiu"] is not None:
            continue
        if texto == queda:
            r[nome].update(caiu=tempo, por=ultimo.get(nome))
        elif m := re.search(dano, texto):
            r[nome]["dano"] += int(m[1])
            ultimo[nome] = m[2].strip()
    return r


def dano_por_alvo(linhas, alvos=CHEFES, leva=LEVA, causa=CAUSA):
    r = {a: {"total": 0, "de": {}, "primeiro": None, "ultimo": None} for a in alvos}
    for tempo, nome, texto in diario(linhas):
        if m := re.search(leva, texto):
            quem, n, alvo = m[2].strip(), int(m[1]), nome
        elif m := re.search(causa, texto):
            quem, n, alvo = m[1].strip(), int(m[2]), m[3].strip()
        else:
            continue
        if alvo in r:
            d = r[alvo]
            d["total"] += n
            d["de"][quem] = d["de"].get(quem, 0) + n
            d["ultimo"] = tempo
            d["primeiro"] = tempo if d["primeiro"] is None else d["primeiro"]
    return r


def lancadas(linhas, equipe=EQUIPE, magias=MAGIAS):
    r = {m: [] for m in magias}
    for tempo, nome, texto in diario(linhas):
        for m in magias if nome in equipe else ():
            if texto.startswith(m + " : "):
                r[m].append((tempo, nome, texto[len(m) + 3:].strip()))
    return r


def compara(antes, depois):
    """cada luta: {"venceu", "segundos", "dano"}. Vitória vale mais que dano; dano só decide se TODAS as lutas ficam do mesmo lado"""
    def meio(lutas, chave):
        return median(x[chave] for x in lutas) if lutas else None
    va, vd = (sum(1 for x in ls if x["venceu"]) for ls in (antes, depois))
    r = {"vitorias": (va, vd), "segundos": (meio(antes, "segundos"), meio(depois, "segundos")), "dano": (meio(antes, "dano"), meio(depois, "dano"))}
    if min(len(antes), len(depois)) < 3:
        return {**r, "veredito": "sem medida"}
    a, d = va * len(depois), vd * len(antes)
    da, dd = [x["dano"] for x in antes], [x["dano"] for x in depois]
    melhor, pior = d > a or (d == a and min(dd) > max(da)), d < a or (d == a and max(dd) < min(da))
    return {**r, "veredito": "melhorou" if melhor else "piorou" if pior else "igual"}


def luta(pasta):
    """o resumo de uma pasta, já impresso; None = não há luta para ler"""
    try:
        linhas = (pathlib.Path(pasta) / "jogo.log").read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        linhas = []
    segundos = 2 * sum("UVREF luta" in x for x in linhas)
    if not segundos:
        print(f"{pasta}: sem jogo.log ou sem luta nele")
        return None
    chefes, equipe = dano_por_alvo(linhas), quem_caiu(linhas)
    fora = {n: c["caiu"] for n, c in quem_caiu(linhas, CHEFES).items() if c["caiu"] is not None}
    total = sum(c["total"] for c in chefes.values())
    print(f"{pasta}: {segundos} s, dano nos chefes {total} ({', '.join(f'{n} {c['total']}' for n, c in chefes.items())}); chefes que caíram {fora or 'nenhum'}")
    print("   equipe:", ", ".join(f"{n} caiu aos {c['caiu']} s por {c['por']}" for n, c in equipe.items() if c["caiu"] is not None) or "todos de pé")
    print("   magias:", {m: [f"{t} s {q} em {a}" for t, q, a in v] for m, v in lancadas(linhas).items()})
    return {"venceu": len(fora) == len(CHEFES), "segundos": segundos, "dano": total}


def main(args):
    corte = args.index("--antes") if "--antes" in args else len(args)
    depois, antes = args[:corte], args[corte + 1:]
    if not depois or ("--antes" in args and not antes):
        print(__doc__)
        return 2
    d, a = [luta(p) for p in depois], [luta(p) for p in antes]
    if None in d + a:
        return 2
    if a:
        print("veredito:", compara(a, d))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
