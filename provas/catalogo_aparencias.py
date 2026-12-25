#!/usr/bin/env python3
"""catalogo_aparencias.py JOGO [--md ARQ] - P98, P101: toda animacao de PERSONAGEM instalada no jogo esta na janela de aparencia, ou tem motivo medido para nao estar. So le.

Personagem = INI com a secao [character] ou [character_old]: os unicos tipos do motor que trocam de corpo com a armadura e desenham arma, escudo e elmo por cima.
Motivo de ficar fora, sempre conferido nos arquivos:
  repetida   mesmo corpo (resref) ou mesmos desenhos de uma que ja esta na lista
  criatura   nao tem figura de inventario no jogo: e monstro que usa o esqueleto de personagem
Sem nenhum dos dois = FALTA NA LISTA. Saida 0 = nada falta; 1 = falta; 2 = nao deu para ler.
"""
import argparse
import re
import sys
import zlib
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
BAM, INI, IDS = 1000, 0x802, 0x3F0
PERSONAGEM = {"character", "character_old"}


def cru(b):
    return zlib.decompress(b[12:]) if b[:4] == b"BAMC" else b


def motivo(resref, bams, da_lista, iguais):
    """(tipo, texto) de uma animacao fora da lista; bams = nomes que comecam por resref; da_lista = {resref: nome}; iguais = nome da lista com os mesmos desenhos, ou None"""
    if resref in da_lista:
        return "repetida", f"mesmo corpo de \"{da_lista[resref]}\", que está na lista"
    if iguais:
        return "repetida", f"desenhos do mapa iguais, byte a byte, aos de \"{iguais}\""
    if not any(n.endswith("INV") for n in bams):
        return "criatura", "não tem figura de inventário no jogo: é criatura, não pessoa"
    return "FALTA", "tem corpo e figura próprios: devia estar na lista"


def ler(jogo):
    from chave_jogo import K
    k = K(jogo)
    ids = k.pega("ANIMATE", IDS).decode("latin1")
    simbolo = {int(m[1], 16): m[2] for m in re.finditer(r"^\s*0x([0-9a-f]+)\s+(\S+)", ids, re.M | re.I)}
    dados = k.ov["M_UVAPAD.LUA"].read_text(encoding="utf-8")
    lista = {int(a): b for a, b in re.findall(r"id = (\d+),.*?nome = '((?:[^'\\]|\\.)*)'", dados)}
    nomes = {n for n, t in k.r if t == INI} | {n[:-4] for n in k.ov if n.endswith(".INI")}
    anim = {}
    for n in sorted(x for x in nomes if re.fullmatch("[0-9A-F]{4}", x)):
        t = k.pega(n, INI).decode("latin1")
        tipo = next((s for s in re.findall(r"^\[(\w+)\]", t, re.M) if s not in ("general", "sounds")), "?")
        anim[int(n, 16)] = (tipo, (re.search(r"^resref=(\S*)", t, re.M) or ["", ""])[1].upper())
    bams = {n for n, t in k.r if t == BAM} | {n[:-4] for n in k.ov if n.endswith(".BAM")}
    return k, simbolo, lista, anim, bams


def mesmos_desenhos(k, bams, a, b):
    """os arquivos do mapa de `a` (sem a figura do inventario) sao iguais aos de `b`; para no primeiro que difere"""
    fins = sorted(n[len(a):] for n in bams if n.startswith(a) and not n.endswith("INV"))
    return bool(fins) and all(b + x in bams for x in fins) and all(cru(k.pega(a + x, BAM)) == cru(k.pega(b + x, BAM)) for x in fins)


def catalogo(jogo):
    k, simbolo, lista, anim, bams = ler(jogo)
    corpo = {}
    for i, nome in lista.items():
        if i in anim:
            corpo.setdefault(anim[i][1], nome)
    linhas = []
    for i, (tipo, rr) in sorted(anim.items()):
        if tipo not in PERSONAGEM:
            continue
        if i in lista:
            linhas.append((i, simbolo.get(i, "-"), rr, "na lista", lista[i]))
            continue
        iguais = None if rr in corpo else next((corpo[outro] for outro in corpo if mesmos_desenhos(k, bams, rr, outro)), None)
        linhas.append((i, simbolo.get(i, "-"), rr, *motivo(rr, [n for n in bams if n.startswith(rr)], corpo, iguais)))
    outros = Counter(t for t, _ in anim.values() if t not in PERSONAGEM)
    return linhas, outros, sorted(set(lista) - set(anim))


def md(linhas, outros, jogo):
    n = Counter(x[3] for x in linhas)
    t = ["# Animações de personagem: quais dá para escolher (P98, P101)", "",
         f"Gerado por `catalogo_aparencias.py` lendo `{Path(jogo).name}`. Não editar à mão.", "",
         f"São {len(linhas)} animações de personagem: {n['na lista']} na janela de aparência, {n['repetida']} repetidas, {n['criatura']} de criatura e {n['FALTA']} que faltam na lista.", "",
         "Personagem é o tipo de animação que troca de corpo com a armadura e mostra arma, escudo e elmo. "
         f"As outras {sum(outros.values())} animações do jogo são de monstro, bicho, gente parada de cidade ou efeito: não mostram o que a pessoa veste, e por isso não entram "
         f"({', '.join(f'{a} {b}' for a, b in outros.most_common())}).", "",
         "| Número | Nome no jogo | Corpo | Situação | Nome na janela, ou motivo |", "|---|---|---|---|---|"]
    t += [f"| 0x{i:04X} | {s} | {r} | {sit} | {txt} |" for i, s, r, sit, txt in sorted(linhas, key=lambda x: (x[3] == "na lista", x[0]))]
    return "\n".join(t) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    try:
        linhas, outros, sem_ini = catalogo(a.jogo)
    except (OSError, KeyError, AttributeError) as e:
        print(f"nao deu para ler {a.jogo}: {e!r}")
        return 2
    if a.md:
        a.md.write_text(md(linhas, outros, a.jogo), encoding="utf-8")
    faltam = [x for x in linhas if x[3] == "FALTA"]
    print(f"{len(linhas)} animacoes de personagem:", dict(Counter(x[3] for x in linhas)))
    for i, s, r, _, txt in faltam:
        print(f"FALTA 0x{i:04X} {s} ({r}): {txt}")
    for i in sem_ini:
        print(f"na lista e sem INI: 0x{i:04X}")
    return int(bool(faltam or sem_ini))


if __name__ == "__main__":
    sys.exit(main())
