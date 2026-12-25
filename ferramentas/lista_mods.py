#!/usr/bin/env python3
"""lista_mods.py - le a lista de mods da LCC (Copper Coronet, https://riwspy.github.io/lcc-docs/en/) e filtra por jogo e categoria.

  python3 ferramentas/lista_mods.py [--html ARQUIVO] [--jogos EET,IWDEE] [--categoria npc] [--ids]
Sem --html, baixa a pagina (publica). Uma linha por mod: categoria | nome | jogos | sinais | enderecos | descricao curta.
Serve para escolher; quem decide se o mod entra e a leitura do .tp2 dele (docs/MODS-IWD-E-NPC.md).
"""
import argparse
import html
import re
import sys
import urllib.request
from pathlib import Path

URL = "https://riwspy.github.io/lcc-docs/en/"
limpo = lambda t: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()  # noqa: E731


def ler(pagina):
    """[{categoria, nome, jogos, sinais, urls, texto}]; a categoria e o ultimo titulo antes do mod"""
    out, cat = [], ""
    for p in re.split(r'(?=<div class="row mod")', pagina):
        if p.startswith('<div class="row mod"'):
            jogos = re.search(r'class="column jeu">(.*?)</div>', p, re.S)
            desc = re.search(r"class=content>(.*?)</div>", p, re.S)
            out.append({"categoria": cat, "nome": limpo(re.search(r"<summary[^>]*>(.*?)</summary>", p, re.S).group(1)),
                        "jogos": re.findall(r"<p>\s*([^<]+)", jogos.group(1)) if jogos else [],
                        "sinais": re.findall(r'aria-label="([^"]+)"', p), "texto": limpo(desc.group(1)) if desc else "",
                        "urls": re.findall(r'href="?([^" >]+)"? target', p.split('class="column desc"')[0])})
        titulos = re.findall(r'<(?:h[1-4]|summary|section|div)[^>]*\bid="?([\w-]+)"?[^>]*>', p.split('class="column desc"')[-1])
        titulos = [t for t in titulos if not re.fullmatch(r"m\d+", t)]
        cat = titulos[-1] if titulos else cat
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--html", type=Path)
    ap.add_argument("--jogos", default="")
    ap.add_argument("--categoria", default="")
    ap.add_argument("--ids", action="store_true", help="so as categorias e quantos mods cada uma tem")
    a = ap.parse_args(argv)
    if a.html:
        pagina = a.html.read_text(errors="replace")
    else:
        pagina = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode()
    mods, quer = ler(pagina), set(filter(None, a.jogos.split(",")))
    mods = [m for m in mods if (not quer or quer & set(m["jogos"])) and a.categoria.lower() in m["categoria"].lower()]
    if a.ids:
        for c in dict.fromkeys(m["categoria"] for m in mods):
            print(c, sum(m["categoria"] == c for m in mods))
        return 0
    for m in mods:
        print(" | ".join((m["categoria"], m["nome"], ",".join(m["jogos"]), "; ".join(m["sinais"]), " ".join(m["urls"]), m["texto"][:170])))
    return 0 if mods else 1


if __name__ == "__main__":
    sys.exit(main())
