#!/usr/bin/env python3
"""so_de_depuracao.py - P340, componente 2350: nada no jogo entrega item que so existia para teste (so le).

Regra do Rafael (29/12/2026): item entra se fizer parte do jogo E dos livros. Reprova (1) quem ainda cite godbow ou princess; (2) item que a conversa de teste (bddebug) da e mais ninguem cita.
Uso: python3 ferramentas/so_de_depuracao.py JOGO     saida 0 = nada; 1 = ha; 2 = falta a conversa
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

FORA = {"godbow", "princess"}
ONDE = ("dlg", "bcs", "sto", "cre", "are", "2da", "spl", "eff", "gam")
DA = re.compile(rb'(?i)(?:give|create)item\w*\("([^"]+)"')


def conferir(l):
    """(citacoes proibidas, itens que so a conversa de teste da)"""
    teste = l.ler("bddebug", "dlg")
    if not teste:
        return None
    dados = {x.decode().lower() for x in DA.findall(teste)}
    pede = re.compile(rb"(?<![\w#])(" + b"|".join(re.escape(x.encode()) for x in sorted(dados | FORA, key=len, reverse=True)) + rb")(?![\w#])")
    vistos, ruins = set(), [f"dlg:bddebug {x}" for x in sorted(dados & FORA)]
    for ext in ONDE:
        for n in l.nomes(ext) if ext != "gam" else ["baldur"]:
            if n == "bddebug":
                continue
            for x in {m.decode() for m in pede.findall(l.ler(n, ext).lower())}:
                vistos.add(x)
                if x in FORA:
                    ruins.append(f"{ext}:{n} {x}")
    return ruins, sorted(dados - vistos - FORA)


def main(argv):
    r = conferir(Leitor(argv[1]))
    if r is None:
        print("sem bddebug.dlg")
        return 2
    print("citam item de teste:", r[0] or "ninguem")
    print("so a conversa de teste da:", r[1] or "nada")
    return int(any(r))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
