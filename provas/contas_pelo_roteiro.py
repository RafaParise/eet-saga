#!/usr/bin/env python3
"""contas_pelo_roteiro.py - o que a saga so registra pelo roteiro da criatura que morre (gatilho Die()); o jogo so e lido (P22; pc-linux, 26/12/2026)

Quem e APRISIONADO sai do mapa sem rodar o roteiro: a conta para, e a porta, a onda ou a missao que espera por ela nao abre mais. Visto em jogo na defesa de Kuldahar.
Lista cada roteiro que, ao morrer, soma ou marca uma variavel que ALGUEM le numa condicao (outro roteiro ou uma conversa). Quem so marca para si mesmo, ou marca o que ninguem le, fica fora.
Uso: python3 contas_pelo_roteiro.py JOGO [--lista | --json]      saida 0; ~15 s
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

import provar_resistencias

DIE = re.compile(r"TR\n37 ")
ACAO = re.compile(r'(?:AC\n|\n)(30|109)OB.*?"([^"]*)" "', re.S)  # 30 = SetGlobal, 109 = IncrementGlobal
FORA = re.compile(r"(?i)^GLOBAL(kill_innocent|iwdcriticaldead)$")  # crime contra inocente e fim de jogo por morte de personagem da historia: aprisionar nao e isso

AMIGOS = {"dynaheir", "neera_", "yoshimox", "willia"}  # recrutavel preso volta com Liberdade: nao morreu para a historia
IMUNES = {"63dmngem", "bdfinal", "gorbat1", "gortan1", "dragsilv"}  # figura unica que a magia nao prende: a marca contaria quem ficou


def blocos(d):
    """[(condicao, resposta)] do .bcs"""
    return [(b[:i], b[i:]) for b in d.split("CR\n")[1:] if (i := b.find("RS\n")) > 0]


def marca(d):
    """{variavel de fora} que este roteiro escreve nos blocos com Die()"""
    return {v for c, r in blocos(d) if DIE.search(c) for _, v in ACAO.findall(r) if v and not v.upper().startswith("LOCALS")}


def levantar(bcs, dlg):
    """{variavel: (quem escreve, quem le)}; bcs e dlg = {nome: texto}"""
    escreve = collections.defaultdict(set)
    for n, d in bcs.items():
        for v in marca(d):
            if not FORA.match(v):
                escreve[v].add(n)
    cita = lambda x: set(re.findall(r'"(?=([^"\n]{1,60})")', x.lower()))  # noqa: E731; sobreposta: no .dlg as aspas nao vem em pares
    condicoes = {f"{n}.bcs": cita("\n".join(c for c, _ in blocos(d))) for n, d in bcs.items()} | {f"{n}.dlg": cita(d) for n, d in dlg.items()}
    out = {}
    for v, q in escreve.items():
        no_bcs, no_dlg = v.lower(), re.sub(r"(?i)^global", "", v).lower()
        le = sorted(n for n, c in condicoes.items() if (no_bcs if n.endswith(".bcs") else no_dlg) in c and not (n[:-4] in q and len(q) == 1 and n.endswith(".bcs")))
        if le:
            out[v] = (sorted(q), le)
    return dict(sorted(out.items(), key=lambda x: x[0].lower()))


def lista(r):
    """os roteiros que o consertos_preso.tph trata"""
    return sorted({n for q, _ in r.values() for n in q} - AMIGOS - IMUNES)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--lista", action="store_true", help="so os nomes dos roteiros")
    ap.add_argument("--json", action="store_true")
    o = ap.parse_args(argv)
    le = provar_resistencias.mm.gm.Leitor(o.jogo)
    r = levantar(*({n: le.ler(n, e).decode("latin-1") for n in le.nomes(e)} for e in ("bcs", "dlg")))
    quem = lista(r)
    if o.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    elif o.lista:
        print(*quem)
    else:
        for v, (q, l) in r.items():
            print(v, "| escreve", ", ".join(q[:5]), "| le", ", ".join(l[:5]))
        print(len(r), "variaveis,", len(quem), "roteiros")
    return 0


if __name__ == "__main__":
    sys.exit(main())
