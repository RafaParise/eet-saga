#!/usr/bin/env python3
"""ler_livro.py - procura e lê uma página dos livros da 2ª edição (so le). Pedidos P319, P322, P325 (28/12/2026).

Livros (sigla do site): PHB, DMG, SP (Skills & Powers), SM (Spells & Magic), CT (Combat & Tactics), TM (Tome of Magic), CFH guerreiro, CTH ladrao,
CPrH sacerdote, CWH mago, CRH patrulheiro, CPaH paladino, CBH bardo, CDH druida, CBE elfo, CBD anao, CBGH gnomo e halfling, HLC niveis altos, AEG, MM.
As paginas ficam so em ~/.cache/eet-livros: sao texto protegido, nunca vao para o git. No docs/ entra a regra resumida, com o link.
Uso: python3 ferramentas/ler_livro.py achar LIVRO|TODOS "expressao"      lista paginas pelo titulo
     python3 ferramentas/ler_livro.py ler LIVRO NUMERO [NUMERO ...] [--max 6000]
     python3 ferramentas/ler_livro.py texto LIVRO|TODOS "expressao"      procura no texto do que ja foi lido
"""
import html
import re
import sys
import time
import urllib.request
from pathlib import Path

BASE = "https://regalgoblins.com/2erules/"
CACHE = Path.home() / ".cache/eet-livros"


def baixar(nome):
    arq = CACHE / nome.replace("/", "_")
    if not arq.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        pedido = urllib.request.Request(BASE + nome, headers={"User-Agent": "Mozilla/5.0"})
        dados = urllib.request.urlopen(pedido, timeout=60).read()
        arq.write_bytes(dados)
        time.sleep(.5)
    return arq.read_bytes().decode("cp1252", "replace")


def indice(xml):
    """[(livro, pagina, titulo)] sem repeticao, na ordem do livro."""
    saida, vistos = [], set()
    for titulo, livro, pagina in re.findall(r'n="N" v="([^"]*)"/>\s*<p n="L" v="(\w+)[\\/]+DD(\d+)\.htm', xml):
        if (livro, pagina) not in vistos:
            vistos.add((livro, pagina))
            saida.append((livro, pagina, html.unescape(titulo)))
    return saida


def limpar(pagina):
    pagina = re.sub(r"(?is)<(script|style|head).*?</\1>", "", pagina)
    pagina = re.sub(r"(?i)</t[dh]>", " | ", pagina)
    pagina = re.sub(r"(?i)<(br|/p|/tr|/h\d|/li|/div)[^>]*>", "\n", re.sub(r"[\r\n]+", " ", pagina))
    linhas = (re.sub(r"\s+", " ", x).strip() for x in html.unescape(re.sub(r"<[^>]+>", "", pagina)).split("\n"))
    return "\n".join(x for x in linhas if x.strip(" |"))


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    maximo = 6000
    if "--max" in a:
        i = a.index("--max")
        maximo = int(a[i + 1])
        del a[i:i + 2]
    if len(a) < 3 or a[0] not in ("achar", "ler", "texto"):
        print(__doc__)
        return 2
    if a[0] == "texto":
        n = 0
        for arq in sorted(CACHE.glob("*_DD*.htm") if a[1] == "TODOS" else CACHE.glob(a[1] + "_DD*.htm")):
            for linha in limpar(arq.read_bytes().decode("cp1252", "replace")).split("\n"):
                if re.search(a[2], linha, re.I):
                    print(f"{arq.stem}: {linha[:300]}")
                    n += 1
        return 0 if n else 1
    if a[0] == "achar":
        achados = [x for x in indice(baixar("pw_toc_6.xml")) if a[1] in ("TODOS", x[0]) and re.search(a[2], x[2], re.I)]
        for livro, pagina, titulo in achados:
            print(f"{livro} {pagina}  {titulo}")
        return 0 if achados else 1
    for n in a[2:]:
        nome = f"{a[1]}/DD{int(n):05d}.htm"
        print(f"== {BASE}{nome}")
        print(limpar(baixar(nome))[:maximo] + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
