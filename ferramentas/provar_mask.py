#!/usr/bin/env python3
"""provar_mask.py - P275, numa COPIA com o componente 2130: o sacerdote de Mask ganha a pericia do livro ao subir de nivel e desarma com ela (28/12/2026).

  niveis   dois sacerdotes nus, um de Mask e um comum, sobem do 0 ao 8 pela tela do jogo (a partida do provar_classes.py); os pontos gravados na ficha: 15 no 1, 45 no 3, 95 no 8; o comum, nada
  desarme  o de Mask, com a ficha que saiu da outra partida, no lugar do clerigo da provar_desarme_jogos.py em Candlekeep: a biblioteca tem de usar 95 mais os ajustes de raca e Destreza, e nao os 34 de um sacerdote comum do nivel 8
Uso: ~/.cache/eet-vaga.sh python3 provar_mask.py COPIA DESTINO --base SAVE --equipe SAVE [--so niveis|desarme] [--so-comparar]    (~2 min e ~2 min)
Saida 0 = certo; 1 = diferente; 2 = sem prova.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_classes as pc  # noqa: E402
import provar_desarme_jogos as dj  # noqa: E402
import ver_ficha_raca as ver  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

v = pc.v
CLERIGO, MASK = 3, 0x402E0000
PERICIA = 91  # efeito que soma em Achar e Desarmar Armadilhas
DEVE = {"baixo": (1, 15), "meio": (3, 45), "fim": (8, 95), "recarga": (8, 95)}
XP = (1, 3001, 110001)
VAZIO = ((0,), 0, 0, "", {})
CASOS = tuple((nome, CLERIGO, kit, (0, 1), XP, (VAZIO,) * 3) for nome, kit in (("sacerdote de Mask", MASK), ("clerigo comum", 0)))


def pericia(efeitos):
    """os pontos gravados na ficha; pelo efeito e nao pelo nome da magia, que o leitor das fichas so traz para os reforcos do 1280 (reprovava 95 certos como 0, 01/01/2027)"""
    return sum(e[1] for e in efeitos if e[0] == PERICIA)


def ajuste(ficha, ler):
    """o que a raca e a Destreza somam em Achar Armadilhas, como no ladrao"""
    def le(nome, linha):
        t = [x.split() for x in ler(nome, "2da").decode("latin-1").splitlines()]
        return next(int(x[1 + t[2].index("FIND_TRAPS")]) for x in t[3:] if x and x[0] == linha)
    raca = ("HUMAN", "ELF", "HALF_ELF", "DWARF", "HALFLING", "GNOME", "HALFORC")[ficha[0x272] - 1]
    return le("skillrac", raca) + le("skilldex", str(ficha[0x23C]))


def niveis(a):
    pc.CASOS, pc.PARTIDAS = CASOS, ((0, 1),)
    pc.conferir = lambda *_: []  # a conta e a daqui
    s = pc.main([str(a.copia), str(a.destino / "niveis"), "--base", str(a.base), "--equipe", str(a.equipe), "--juntas", "1", *["--so-comparar"] * a.so_comparar])
    if s:
        return ["SEM PROVA: os dois nao subiram de nivel"]
    ruim = []
    for quando, (nivel, deve) in DEVE.items():
        g = v.gam_de(v.ultimo(a.destino / "niveis/partida0" / quando)).read_bytes()
        for (nome, *_), (_, f), certo in zip(CASOS, v.criados(g), (deve, 0)):
            tem = f[0x234], pericia(ver.resumo(f)["efeitos"])
            ruim += [f"{nome}, {quando}: nivel e pericia {tem}, esperava {(nivel, certo)}"] if tem != (nivel, certo) else []
    return ruim


def desarme(a):
    de = v.ultimo(a.destino / "niveis/partida0/fim")
    if not de:
        return ["SEM PROVA: falta a partida dos niveis"]
    mask, velho = v.criados(v.gam_de(de).read_bytes())[0][1], v.criados
    v.criados = lambda g: [(reg, mask if f[0x273] == CLERIGO else f) for reg, f in velho(g)]
    try:
        s = dj.main([str(a.copia), str(a.destino / "desarme"), "--base", str(a.base), "--equipe", str(a.equipe), "--areas", "bg0504", *["--so-comparar"] * a.so_comparar])
    finally:
        v.criados = velho
    if s == 2:
        return ["SEM PROVA: a partida do desarme nao acabou"]
    log = (a.destino / "desarme-biblioteca.txt").read_text(encoding="utf-8", errors="replace")
    deve = 95 + ajuste(mask, Leitor(a.copia).ler)
    usou = {int(x) for x in re.findall(r"(?m)^(?:acerta|erra) .+ (\d+) \d+$", log)}
    return (["o desarme falhou"] if s else []) + ([f"a biblioteca usou a pericia {sorted(usou)}, esperava {deve}"] if usou != {deve} else [])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so", choices=("niveis", "desarme"))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.destino.mkdir(parents=True, exist_ok=True)
    ruim = []
    for f in (niveis, desarme):
        if a.so in (None, f.__name__) and not any(x.startswith("SEM PROVA") for x in ruim):
            ruim += f(a)
    print(*ruim or ["o sacerdote de Mask ganha 15% por nivel, ate 95%, e desarma com ela; o clerigo comum nao ganha nada"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
