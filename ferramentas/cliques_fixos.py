#!/usr/bin/env python3
"""cliques_fixos.py - que botao fica embaixo de cada posicao de tela (1280x720), em um ou mais ui.menu (so le)

  cliques_fixos.py X,Y[@MENU,MENU...] ... --menu ROTULO=ARQUIVO [--menu ...]
x = 160 + X*0,9375 so vale para menu centrado de 1024x768: menu menor e centrado (ou encostado) pela medida dos elementos dele.
"""
import argparse
import re
from pathlib import Path

ESC, LARG, ALT = 0.9375, 1280 / 0.9375, 768
CLICA = {"button", "list", "edit", "slider", "scrollbar", "map", "worldmap", "text"}


def menus(texto):
    """{nome: (align, [(tipo, area, dizeres, acao)])}"""
    texto = re.sub(r"(?s)`.*?`", "", texto)
    out = {}
    for bl in re.split(r"(?m)^menu\b", texto)[1:]:
        n = re.search(r"(?m)^\s*name\s+['\"]([^'\"]+)['\"]", bl)
        if not n:
            continue
        al = re.search(r"(?m)^\s*align\s+(.+?)\s*$", bl[:n.end() + 200])
        its = []
        # elemento em varias linhas, ou numa so (os lugares do inventario)
        for m in re.finditer(r"(?ms)^[ \t]+(\w+)[ \t]*\n\s*\{(.*?)^\s*\}|^[ \t]+(slot)[ \t]*\{([^\n]*)\}", bl):
            tipo, corpo = m[1] or m[3], m[2] or m[4] or ""
            a = re.search(r"\barea\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)", corpo)
            if a:
                t = re.findall(r"(?m)^\s*(?:text|text lua|tooltip(?: lua)?)\s+(?!style|align|point|useFont|upper|on|off)(.+?)\s*$", corpo) \
                    + re.findall(r"\bslotinfo\s+(\S+)", corpo)
                ac = re.search(r"(?s)\baction\s*\n?\s*['\"](.*?)['\"]\s*\n", corpo)
                its.append((tipo, tuple(map(int, a.groups())), " ; ".join(x.strip("'\" ") for x in t), re.sub(r"\s+", " ", ac[1]).strip() if ac else ""))
        ds = re.search(r"(?m)^\s*offset\s+(-?\d+)\s+(-?\d+)", bl[:n.end() + 200])
        out[n[1]] = ((al[1] if al else "center center") + (f"|{ds[1]} {ds[2]}" if ds else ""), its)
    return out


def origem(align, its):
    """canto do menu na tela logica (1365 x 768): sem tamanho escrito, o menu mede o que os elementos dele ocupam e e alinhado por essa medida"""
    linha, _, desvio = align.partition("|")
    p = linha.split()
    w = max((x + l for _, (x, _, l, _), _, _ in its), default=1024)
    h = max((y + a for _, (_, y, _, a), _, _ in its), default=768)
    x = 0 if "left" in p[:1] else LARG - w if "right" in p[:1] else (LARG - w) / 2
    y = 0 if "top" in p[1:2] else ALT - h if "bottom" in p[1:2] else (ALT - h) / 2
    dx, dy = (int(n) for n in desvio.split()) if desvio else (0, 0)
    return x + dx, y + dy


def centro(ms, menu, i):
    """centro do elemento i do menu, na tela de 1280x720"""
    al, its = ms[menu]
    ox, oy = origem(al, its)
    x, y, w, h = its[i][1]
    return round((ox + x + w / 2) * ESC), round((oy + y + h / 2) * ESC)


def achar(ms, alvo):
    """centro do botao: MENU/PALAVRA (do texto, da dica, do lugar do inventario ou, por ultimo, da acao); #N = o N-esimo com a palavra; A|B = o primeiro que existir"""
    for um in alvo.split("|"):
        menu, _, palavra = um.partition("/")
        palavra, _, n = palavra.partition("#")
        its = ms[menu][1] if menu in ms and palavra else []
        certo = re.compile(rf"\b{re.escape(palavra)}\b")
        for onde in (2, 3):
            quais = [i for i, it in enumerate(its) if it[0] in CLICA | {"slot"} and certo.search(it[onde])]
            if len(quais) >= int(n or 1):
                return centro(ms, menu, quais[int(n or 1) - 1])
    return None


def embaixo(ms, px, py, so=None):
    out = []
    for n, (al, its) in ms.items():
        if so and n not in so:
            continue
        ox, oy = origem(al, its)
        x, y = px / ESC - ox, py / ESC - oy
        for tipo, (a, b, w, h), t, ac in its:
            if tipo in CLICA and a <= x < a + w and b <= y < b + h and (tipo not in ("text",) or ac):
                out.append((n, tipo, t, ac, (a, b, w, h)))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pontos", nargs="+")
    p.add_argument("--menu", action="append", required=True)
    a = p.parse_args()
    lidos = [(r, menus(Path(f).read_text(encoding="utf-8", errors="replace"))) for r, f in (m.split("=", 1) for m in a.menu)]
    for q in a.pontos:
        xy, _, so = q.partition("@")
        x, y = map(int, xy.split(","))
        print(f"== {q}")
        for r, ms in lidos:
            for n, tipo, t, ac, ar in embaixo(ms, x, y, so.split(",") if so else None):
                print(f"   {r:7} {n} | {tipo} {ar} | {t[:50]} | {ac[:90]}")


if __name__ == "__main__":
    main()
