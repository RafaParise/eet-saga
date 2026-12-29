#!/usr/bin/env python3
"""cores_da_fala.py - P183: a cor de cada resposta bate com o que ela faz na conta de virtude? (so le; 29/12/2026)

Le todas as conversas e refaz a regra do componente 2240 por outro caminho: a acao que soma em UVVIRT da verde, a que tira da vermelho, as irmas da mesma fala dao azul, o resto fica sem cor.
A resposta sem peso que segue sozinha ate uma fala que pesa vale por ela. Com --antes JOGO, prova tambem que nenhuma palavra mudou (os dois jogos com as mesmas conversas).
Uso: python3 cores_da_fala.py JOGO [--antes JOGO]      ~20 s; saida 0 = 0 diferenca e ha cor; 1 = diferenca; 2 = o 2240 nao esta la
"""
import argparse
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import portas_do_mau as portas  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from texto_do_jogo import linhas_dlg  # noqa: E402

COR = {"ff60d860": 1, "ff5020ff": -1, "ffffb878": 0}
RE_CONTA = re.compile(r'"(?:GLOBAL)?UVVIRT",(?:"GLOBAL",)?(-?)[1-9]')
RE_COR = re.compile(r"\^0x([0-9a-f]{8})(.*)\^-\Z", re.S)
FORA = {"bddebug"}
VOLTAS = 6


def grafo(dlgs):
    """dlgs: {conversa: bytes}; o texto de cada resposta e o numero dele"""
    g = {}
    for n, b in dlgs.items():
        g |= portas.ler(linhas_dlg(n.lower(), b, str))
    return g


def esperado(g):
    """({(conversa, fala, resposta): 1 soma, -1 tira, 0 irma}, so das falas em que algo pesa; as conversas de passagem, que nao somam nada mas levam a uma que soma)"""
    def junta(s):
        return -1 if -1 in s else max(s, default=0)

    def acao(k, r):
        return junta([-1 if x == "-" else 1 for x in RE_CONTA.findall(r[2])]) if k[0] not in FORA else 0

    peso = {}  # {fala que segue sozinha: peso}; todos os caminhos contam (o companheiro que se intromete abre varios); se um tira, tira
    sozinhas = {k: v[2] for k, v in g.items() if v[2] and k[0] not in FORA and not any(r[1] for r in v[2])}
    for _ in range(VOLTAS):
        peso = {k: p for k, rs in sozinhas.items() if (p := junta([acao(k, r) or peso.get(r[3], 0) for r in rs]))}

    out = {}
    for k, (_, _, rs) in g.items():
        if k[0] in FORA:
            continue
        p = {i: acao(k, r) or peso.get(r[3], 0) for i, r in enumerate(rs, 1) if r[1]}
        if any(p.values()):
            out |= {(*k, i): v for i, v in p.items()}
    return out, {k[0] for k in [*peso, *out]} - {k[0] for k, v in g.items() if any("UVVIRT" in r[2] for r in v[2])}


def comparar(g, txt):
    """(diferencas, contagem por cor)"""
    quer, dif, n = esperado(g)[0], [], collections.Counter()
    for k, (_, _, rs) in g.items():
        for i, r in enumerate(rs, 1):
            if r[1]:
                t = txt(int(r[1]))
                m = RE_COR.match(t)
                tem = COR.get(m[1], "outra") if m else None
                n[tem] += 1
                if tem != quer.get((*k, i)) and t:
                    dif.append((*k, i, quer.get((*k, i)), tem))
    return dif, n


def palavras(g, txt, g0, txt0):
    """as respostas cujo texto, sem a cor, nao e o de antes"""
    sem = lambda t: (RE_COR.match(t) or [0, 0, t])[2]  # noqa: E731
    return [(*k, i) for k, v in g0.items() for i, (a, d) in enumerate(zip(v[2], g[k][2]), 1) if a[1] and txt0(int(a[1])) != sem(txt(int(d[1])))]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--antes", type=Path)
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    if not l.ler("m_uvcor", "lua"):
        print("sem o componente 2240 (m_uvcor.lua)")
        return 2
    todas = lambda x: grafo({n: x.ler(n, "dlg") for n in x.nomes("dlg")})  # noqa: E731
    g = todas(l)
    print("de passagem:", " ".join(sorted(esperado(g)[1])))
    dif, n = comparar(g, l.txt)
    print(f"verde {n[1]}, vermelho {n[-1]}, azul {n[0]}, sem cor {n[None]}, cor estranha {n['outra']}; diferencas {len(dif)} {dif[:5]}")
    if a.antes:
        l0 = Leitor(a.antes)
        p = palavras(g, l.txt, todas(l0), l0.txt)
        print(f"respostas com palavra mudada: {len(p)} {p[:5]}")
        dif += p
    return 1 if dif or not n[1] or not n[-1] else 0


if __name__ == "__main__":
    sys.exit(main())
