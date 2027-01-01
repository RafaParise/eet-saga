#!/usr/bin/env python3
"""provar_retratos_recrutaveis.py - P419, numa COPIA: foto das telas do retrato pequeno com seis recrutaveis na equipe (univo-core, 01/01/2027)

As mesmas telas da provar_retratos_telas.py (barra, inventario, ficha, conversa, quem sai, salvar, carregar), com a ficha de seis companheiros no lugar dos seis do Rafael.
  depois   com o que o retratos_da_equipe.py --ligar e o retratos_recrutaveis.py --ligar escreveriam (so durante a prova)
  antes    a copia como esta
Uso: ~/.cache/eet-vaga.sh python3 provar_retratos_recrutaveis.py COPIA DESTINO [--casos antes,depois]     (~2 min cada)
Saida 0 = todas as fotos sairam, e nenhuma e a mesma cena da barra (OLHAR cada uma); 2 = faltou foto, ou uma conversa cobriu as telas
"""
import argparse
import itertools
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

import provar_retratos_telas as t
import retratos_recrutaveis as q

p, m = t.p, t.m
SEIS = ("khalid", "jaheir", "imoen", "branwe", "garric", "mazzy11")  # sem o Minsc: ele entra como setimo, para abrir a tela "quem sai". Sem Edwin com Neera: ele exige que ela saia, e a conversa cobriu todas as telas (01/01/2027)
TELAS = [x for x in t.FOTOS if x != "importar"]


def postos(copia, caso):
    out = t.postos(copia, caso)
    if caso == "depois":
        out.update(q.mudancas(copia))
    return out


def gente(copia, caso):
    novas, l = q.planejar(copia)[0], m.Leitor(copia)
    falta = [n for n in SEIS if n not in novas]
    if falta:
        raise SystemExit(f"nao sao fichas de recrutavel nesta copia: {falta}")
    return [(n.encode(), novas[n] if caso == "depois" else l.ler(n, "cre")) for n in SEIS]


def mudou(a, b):
    """fracao dos pontos que mudaram de verdade entre duas fotos"""
    h = ImageChops.difference(Image.open(a).convert("L"), Image.open(b).convert("L")).histogram()
    return sum(h[24:]) / sum(h)


def cobertas(fotos):
    """pares de telas diferentes com a mesma cena: {nome: arquivo} -> [(a, b)]"""
    return [(a, b) for a, b in itertools.combinations(sorted(fotos), 2) if mudou(fotos[a], fotos[b]) < 0.05]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="depois")
    a = ap.parse_args(argv)
    falta, iguais = [], []
    for c in a.casos.split(","):
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as d:
            base = Path(d) / "000000007-Prova"
            base.mkdir()
            for f in p.BASE.iterdir():
                b = f.read_bytes()
                (base / f.name).write_bytes(m.com_equipe(b, gente(a.copia, c)) if f.name.lower() == "baldur.gam" else b)
            partes = {c: (t.PASSOS, t.fases()), c + "-menus": (t.MENUS, t.fases()[:2] + [(500, "uvLog('mundo.')")])}
            x = p.rodar(a.copia, a.destino, {n: f for n, (_, f) in partes.items()}, {n: z for n, (z, _) in partes.items()}, base=base, juntos=2, postos=lambda: postos(a.copia, c))
        for n, linhas in x.items():
            print(n, *linhas, sep="\n   ")
        tem = {f.stem: f for d in partes for f in (a.destino / d).glob("*.png")}
        falta += [f"{c}/{n}" for n in TELAS if n not in tem]
        iguais += [f"{c}: {x} = {y}" for x, y in cobertas({n: tem[n] for n in TELAS if n in tem})]
    print("SEM PROVA, falta foto: " + ", ".join(falta) if falta else "todas as fotos sairam: olhar cada uma")
    if iguais:
        print("SEM PROVA, a mesma cena em telas diferentes (conversa por cima?): " + "; ".join(iguais))
    return 2 if falta or iguais else 0


if __name__ == "__main__":
    sys.exit(main())
