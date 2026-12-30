#!/usr/bin/env python3
"""pesos_dos_bandos.py - P239: em que pontos de surgimento o peso escrito faz sair quase sempre o mesmo bando? So le (univo-core, 30/12/2026)

Com o bit 0x20 do modo (0x7a) o motor sorteia pelos pesos de 0x98, um byte por criatura; sem ele, por igual (docs/ENCONTROS-FORMULA.md da EET). Ponto de um bando so aparece com 100%.
Uso: python3 pesos_dos_bandos.py JOGO [--acima 60] [--md ARQ]     (~10 s)      Saida 0 = nenhum acima; 1 = ha; 2 = nenhum ponto de bando no jogo
"""
import argparse
import os
import struct
import sys
from pathlib import Path

sys.path.insert(0, os.environ.get("EET_FERRAMENTAS") or str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))


def parte(modo, pesos, quem):
    """[(bando, % do sorteio)], somando o bando que aparece mais de uma vez na lista, do maior ao menor"""
    w = list(pesos[:len(quem)]) if modo & 0x20 else [1] * len(quem)
    if not sum(w):
        w = [0] * (len(quem) - 1) + [1]  # pesos todos em 0: sai sempre o ultimo
    soma = {}
    for q, p in zip(quem, w):
        soma[q] = soma.get(q, 0) + p
    return sorted(((q, 100 * p / sum(w)) for q, p in soma.items()), key=lambda z: -z[1])


def main(argv=None):
    import provar_encontros as e
    from lojas_itens import Leitor
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--acima", type=float, default=60)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    l, todos, ruins = Leitor(a.jogo), 0, []
    for n in sorted(l.nomes("are")):
        d = l.ler(n, "are")
        for i, t in enumerate(e.pontos(d) if d else (), 1):
            if t["quem"] and any(q.startswith("rdu") for q in t["quem"]):
                todos += 1
                z = t["z"]
                v = parte(struct.unpack_from("<H", d, z + 0x7A)[0], d[z + 0x98:z + 0xA2], t["quem"])
                if v[0][1] > a.acima:
                    ruins.append((n, i, v))
    texto = [f"# Pontos em que um bando passa de {a.acima:.0f}% do sorteio (P239)", "", f"Gerado por `pesos_dos_bandos.py` na `{a.jogo.name}`: {len(ruins)} de {todos} pontos de bando. Conta feita nos arquivos, não em partida.", "",
             "| Área | Ponto | Bandos e parte de cada um |", "|---|---|---|", *(f"| {n} | {i} | {', '.join(f'{q} {p:.0f}%' for q, p in v)} |" for n, i, v in ruins)]
    if a.md:
        a.md.write_text("\n".join(texto) + "\n", encoding="utf-8")
    print("\n".join(texto))
    return 2 if not todos else int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
