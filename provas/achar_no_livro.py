#!/usr/bin/env python3
"""achar_no_livro.py - acha a pagina de um item no Guia do Mestre da 2a edicao (ajuda do CD oficial, discmaster.textfiles.com) sem raspar o livro (univo-core, 30/12/2026)
O indice de la nao lista item por item, mas as paginas estao em ordem alfabetica: busca binaria pelo nome, uns 5 pedidos por item, UM POR VEZ e com pausa (o acervo proibe raspar).
Pagina lida fica na guarda do conferir_fontes.py e nao e pedida de novo.
Uso: python3 achar_no_livro.py [--parte itens|cajados|varinhas|bastoes|aneis] "Horn of Valhalla" ["Gem of Seeing" ...]
Saida 0 = todos achados; 1 = algum nome nao esta (mostra o vizinho); 2 = a pagina nao abriu
"""
import argparse
import re
import sys
import time

import conferir_fontes as cf

LINK = "https://discmaster.textfiles.com/file/30444/AD%26D%20Core%20Rules%202.0%20Expansion.iso/webhelp/dmg/dd{:05d}.htm?html=true"
PARTES = {"itens": (869, 1070), "cajados": (833, 845), "varinhas": (848, 866), "bastoes": (818, 830), "aneis": (782, 815)}
PAUSA = 1.2


def abrir(n):
    antes = time.time()
    t = cf.pagina(LINK.format(n))
    if t.startswith("\0"):
        raise SystemExit(f"SEM PROVA: a pagina {n} nao abriu: {t[1:90]}")
    if time.time() - antes > 0.05:  # veio da rede
        time.sleep(PAUSA)
    return re.sub(r"\s+", " ", t).strip()


def nome(texto):
    t = re.sub(r"^.*?\((?:Dungeon Master Guide|DMG)\) ?", "", texto)
    return re.sub(r"^List of (Magical Items|Wands|Rods|Rings|Staves) ", "", t).split(":")[0].strip()


def chave(s):
    return re.sub(r"[^a-z ]", "", s.lower()).strip()


def achar(alvo, a, b, ler=abrir):
    """(pagina, texto, achou): a primeira pagina cujo nome nao vem antes do alvo; olha duas de cada lado, porque o livro tem pagina fora de ordem (Books antes de Book)"""
    ini, fim = a, b
    while a < b:
        m = (a + b) // 2
        if chave(nome(ler(m))) < chave(alvo):
            a = m + 1
        else:
            b = m
    for n in dict.fromkeys(min(max(a + d, ini), fim) for d in (0, 1, -1, 2, -2)):
        t = ler(n)
        if chave(nome(t)).startswith(chave(alvo)):
            return n, t, True
    return a, ler(a), False


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nomes", nargs="+")
    ap.add_argument("--parte", choices=PARTES, default="itens")
    o = ap.parse_args(argv)
    faltou = 0
    for alvo in o.nomes:
        n, t, achou = achar(alvo, *PARTES[o.parte])
        faltou += not achou
        print(f"{'ACHADO' if achou else 'NAO ESTA, o vizinho e'} {nome(t)} | {LINK.format(n)}\n  {t[:1500]}")
    return int(bool(faltou))


if __name__ == "__main__":
    sys.exit(main())
