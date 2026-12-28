#!/usr/bin/env python3
"""provar_telas_iwd2.py - P83, numa COPIA: as telas do IWD2 em CADA jogo da saga, e as janelas que saem da ficha, em foto.

  jogos-a, jogos-b   uma partida anda por tres jogos cada: jogo, inventario, ficha, janela de aparencia (P110), diario, mapa e livro de magias em cada um
  janelas            personalizar, retrato, sons, roteiro, biografia, informacao e exportar
Programa confere so o que da para conferir: toda foto saiu, cada tela e diferente da vista do jogo (tela que nao abriu sai igual) e o log nao tem erro de interface. A CARA da tela se olha na folha.png.
Saida 0 = tudo; 1 = erro de interface; 2 = falta foto ou area.
Uso: python3 provar_telas_iwd2.py COPIA DESTINO --base SAVE [--casos janelas,jogos-a] [--so-comparar]
"""
import argparse
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import folga  # noqa: E402
import prova_rapida as p  # noqa: E402

# areas sem gente e sem roteiro: a BD0120 abre conversa na chegada, e com conversa aberta nenhuma tela abre (25/12)
JOGOS = {"jogos-a": (("bg1", "BG2600"), ("sod", "BD0071"), ("bg2", "AR0318")), "jogos-b": (("tob", "AR5009"), ("iwd1", "ID1102"), ("iwd2", "IW6800"))}
MESMA = 4  # medido em 25/12: tela que nao abriu da 0 a 1; a mais parecida das que abriram, mais de 10
TELAS = (("inventario", "i"), ("ficha", "r"), ("diario", "j"), ("mapa", "m"), ("magias", "w"))
# janela: (texto do botao, fecha com)
JANELAS = (("retrato", "APPEARANCE_BUTTON"), ("sons", "SOUNDS_BUTTON"), ("roteiro", "SCRIPT_BUTTON"), ("biografia", "BIOGRAPHY_BUTTON"))
ERRO = re.compile(r".*(?:Invalid token|attempt to(?! index field '\?')|syntax error|bad argument|string not found: [A-Z0-9_]+$).*", re.M)  # texto escrito direto no botao ("Guia") tambem da "not found" e aparece certo; chave de verdade e toda maiuscula


def fases(caso):
    out = [(3000, "game:SelectAll()")]
    for nome, area in JOGOS.get(caso, ()):
        # as fotos de um jogo levam uns 25 s; a viagem seguinte so sai depois
        out += [(9000, f"uvA('') game:SelectAll() uvC:MoveToArea('{area}')"), (40000, f"uvLog('chegou {nome} ' .. tostring(currentAreaResref or '?'))")]
    return out + [(500, "uvLog('acabou')")]


def passos(caso):
    if caso == "janelas":
        t = "log:UVREF.acabou tecla:r espera:2 foto:ficha clique:CHARACTER/CUSTOMIZE_BUTTON espera:1.5 foto:personalizar "
        for nome, botao in JANELAS:
            t += f"clique:CHARACTER_CUSTOMIZE/{botao} espera:1.5 foto:{nome} tecla:Escape espera:1.2 "
        return t + "tecla:Escape espera:1.2 foto:voltou clique:CHARACTER/EXPORT_BUTTON espera:1.5 foto:exportar tecla:Escape espera:1.2 clique:CHARACTER/INFORMATION_BUTTON espera:1.5 foto:informacao"
    t = ""
    for nome, _ in JOGOS[caso]:
        t += f"log:UVREF.chegou.{nome} log:UVREF.chegou.{nome} espera:1.5 foto:{nome}-jogo "
        for tela, k in TELAS:
            t += f"tecla:{k} espera:1.6 foto:{nome}-{tela} "
            if tela == "inventario":  # P110: o quadrado de cor abre a mesma janela de aparencia da criacao, em qualquer jogo; sai pelo Cancelar
                t += f"clique:488,254 espera:1.6 foto:{nome}-aparencia clique:637,673 espera:1 "
            t += "tecla:Escape espera:0.8 "
    return t.strip()


def fotos(caso):
    return re.findall(r"foto:(\S+)", passos(caso))


def folha(pasta, nomes, colunas=7, larg=560):
    alto = larg * 9 // 16
    im = Image.new("RGB", (colunas * larg, -(-len(nomes) // colunas) * alto))
    for i, n in enumerate(nomes):
        if (pasta / f"{n}.png").is_file():
            q = Image.open(pasta / f"{n}.png").convert("RGB").resize((larg, alto))
            ImageDraw.Draw(q).text((5, 3), n, fill="yellow")
            im.paste(q, (i % colunas * larg, i // colunas * alto))
    im.save(pasta / "folha.png")


def igual(a, b):
    """as duas fotos mostram a mesma tela? diferenca media por ponto, em cinza e reduzidas; tocha e bandeira mexem menos que isso"""
    q = [Image.open(x).convert("L").resize((64, 36)).tobytes() for x in (a, b)]
    return sum(abs(x - y) for x, y in zip(*q)) / len(q[0]) < MESMA


def conferir(pasta, caso):
    """(erros de interface, o que falta)"""
    log = (pasta / "jogo.log").read_text(errors="replace") if (pasta / "jogo.log").is_file() else ""
    falta = [f"foto {n}" for n in fotos(caso) if not (pasta / f"{n}.png").is_file()]
    falta += [f"chegar a {n}" for n, _ in JOGOS.get(caso, ()) if f"UVREF chegou {n}" not in log]
    for n, _ in JOGOS.get(caso, ()):
        falta += [f"abrir {f} (igual a vista do jogo)" for f in fotos(caso) if f.startswith(n + "-") and f != f"{n}-jogo"
                  and (pasta / f"{f}.png").is_file() and (pasta / f"{n}-jogo.png").is_file() and igual(pasta / f"{f}.png", pasta / f"{n}-jogo.png")]
    return list(dict.fromkeys(ERRO.findall(log))), falta


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--casos", default="janelas,jogos-a,jogos-b")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--juntos", type=int, default=1)
    a = ap.parse_args(argv)
    if set(a.casos.split(",")) - {"janelas", *JOGOS}:
        ap.error(f"caso que nao existe: {a.casos}. Existem: {','.join(['janelas', *JOGOS])}")
    casos = a.casos.split(",")
    if not a.so_comparar:
        folga.rodar(p, a.copia, a.destino, {c: fases(c) for c in casos}, {c: passos(c) for c in casos}, base=a.base)
    ruim = 0
    for c in casos:
        if not (a.destino / c).is_dir():
            print(f"SEM PROVA: não há a pasta {a.destino / c}")
            return 2
        erros, falta = conferir(a.destino / c, c)
        folha(a.destino / c, fotos(c), 3 if c == "janelas" else 7)
        print(f"{c}: {a.destino / c}/folha.png, {len(fotos(c)) - sum(x.startswith('foto') for x in falta)} de {len(fotos(c))} fotos", *erros, *(f"falta {x}" for x in falta), sep="\n   ")
        ruim = 1 if erros else ruim or (2 if falta else 0)
    return ruim


if __name__ == "__main__":
    sys.exit(main())
