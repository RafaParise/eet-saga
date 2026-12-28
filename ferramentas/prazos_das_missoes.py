#!/usr/bin/env python3
"""prazos_das_missoes.py - os prazos em dias que correm em silencio e o que acontece quando vencem (so le o jogo; pedido P285, 27/12/2026)

Fonte: SetGlobalTimer nas conversas (.dlg) e nos roteiros (.bcs), com a duracao do gtimes.ids; e tudo o que so acontece depois de GlobalTimerExpired da mesma variavel.
Numa conversa, segue da fala que o prazo abre ate o fim dela; num roteiro, le as acoes do bloco. Consequencias: SAI (sai do grupo), SOME (vai embora), MORRE, ATACA.
"-" = o prazo vence e nada disso aparece: ou e so conversa que volta, ou a perda esta em texto e variavel, que este programa nao julga. Prazo por bloco de descanso e hora do dia ficam de fora.
Uso: python3 ferramentas/prazos_das_missoes.py JOGO [--json ARQ] [--dias N] [--todos]        saida 0 = leu; 2 = nao deu para ler
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402
from missoes_exclusivas import RE_AC, RE_RS, RE_FIM_AC, ler_dlg  # noqa: E402

DIA = 7200
PERDAS = {"leaveparty": "SAI", "escapearea": "SOME", "escapeareamove": "SOME", "escapeareadestroy": "SOME", "escapeareaobject": "SOME", "escapeareaobjectmove": "SOME", "destroyself": "SOME",
          "deactivate": "SOME", "kill": "MORRE", "enemy": "ATACA"}
RE_POE = re.compile(r'(?<!\w)SetGlobalTimer\(\s*"([^"]+)"\s*,\s*"[^"]+"\s*,\s*(\w+)\s*\)', re.I)
RE_VENCE = re.compile(r'(!?)\s*(?<!\w)GlobalTimer(Not)?Expired\(\s*"([^"]+)"', re.I)
RE_FAZ = re.compile(r"(?<!\w)(\w+)\(")
RE_TR = re.compile(r'TR\r?\n(\d+) -?\d+ (\d+) -?\d+ -?\d+ "([^"]*)" "([^"]*)"')  # prazo: nome e escopo em textos separados ("CurseTimer" "LOCALS"); nas acoes vem colado


def ids(t):
    """{nome minusculo: numero} de um .ids (acoes, gatilhos e tempos)"""
    out = {}
    for x in t.splitlines():
        p = x.split(None, 1)
        if len(p) == 2 and re.fullmatch(r"0x[0-9a-fA-F]+|\d+", p[0]):
            out[p[1].split("(")[0].strip().lower()] = int(p[0], 0)
    return out


def vencidos(t):
    """as variaveis cujo prazo o texto exige VENCIDO"""
    return {m[3].lower() for m in RE_VENCE.finditer(t) if bool(m[1]) == bool(m[2])}


def perdas(t):
    return {PERDAS[m[1].lower()] for m in RE_FAZ.finditer(t) if m[1].lower() in PERDAS}


def das_conversas(conversas, tempos):
    """(poe {var: {(segundos, onde)}}, vence {var: {onde: consequencias}})"""
    poe, vence = collections.defaultdict(set), collections.defaultdict(dict)
    for n, (es, rs) in conversas.items():
        for i, (a, q, c) in enumerate(es):
            for j in range(a, min(a + q, len(rs))):
                for m in RE_POE.finditer(rs[j][3]):
                    v = m[2].lower()
                    s = int(v) if v.isdigit() else tempos.get(v)
                    if s is not None:
                        poe[m[1].lower()].add((s, f"{n}.dlg fala {i}"))
                for var in vencidos(rs[j][2]):
                    vence[var][f"{n}.dlg fala {i} resposta {j - a + 1}"] = perdas(rs[j][3]) | _adiante(conversas, rs[j][4], rs[j][5])
            for var in vencidos(c or ""):
                vence[var][f"{n}.dlg fala {i}"] = _adiante(conversas, n, i)
    return poe, vence


def _adiante(conversas, n, i):
    """o que a conversa faz da fala (n, i) em diante, em qualquer resposta"""
    vistos, fila, out = {(n, i)}, [(n, i)], set()
    while fila:
        n, i = fila.pop()
        if n not in conversas or i >= len(conversas[n][0]):
            continue
        (a, q, _), rs = conversas[n][0][i], conversas[n][1]
        for r in rs[a:a + q]:
            out |= perdas(r[3])
            if (r[4], r[5]) not in vistos:
                vistos.add((r[4], r[5]))
                fila.append((r[4], r[5]))
    return out


def dos_roteiros(roteiros, acoes, gatilhos, poe, vence):
    """soma os roteiros compilados {nome: texto} aos dois dicionarios"""
    faz, exp, nao, liga = {acoes[k]: v for k, v in PERDAS.items() if k in acoes}, gatilhos["globaltimerexpired"], gatilhos["globaltimernotexpired"], acoes["setglobaltimer"]
    for n, t in roteiros.items():
        for i, b in enumerate(re.split(r"(?:^|\n)CR\r?\n", t)):
            if not RE_RS.search(b):
                continue
            antes, depois = RE_RS.split(b, 1)
            fim = set()
            for a in RE_AC.finditer(depois):
                num, f = int(a[1]), RE_FIM_AC.search(a[2].strip())
                if num in faz:
                    fim.add(faz[num])
                if num == liga and f:
                    poe[f[2][6:].lower()].add((int(f[1]), f"{n}.bcs"))
            for m in RE_TR.finditer(antes):
                if int(m[1]) == (nao if int(m[2]) & 1 else exp):
                    vence[(m[3] if m[4] else m[3][6:]).lower()][f"{n}.bcs bloco {i}"] = fim


def levantar(l):
    ler = lambda n: ids(l.ler(n, "ids").decode("latin-1"))  # noqa: E731
    poe, vence = das_conversas({n: ler_dlg(l.ler(n, "dlg")) for n in l.nomes("dlg")}, ler("gtimes"))
    dos_roteiros({n: l.ler(n, "bcs").decode("latin-1") for n in l.nomes("bcs")}, ler("action"), ler("trigger"), poe, vence)
    return poe, vence


def tabela(poe, vence, dias=1):
    """[{prazo, dias, poe, vence, perde}] so de quem tem prazo de `dias` ou mais; os dias em ordem de tamanho"""
    out = []
    for var, q in sorted(poe.items()):
        ds = sorted({s for s, _ in q if s >= dias * DIA})
        if ds:
            v = vence.get(var, {})
            out.append({"prazo": var, "dias": [round(s / DIA, 1) for s in ds], "poe": sorted({o for s, o in q if s >= dias * DIA}), "vence": {k: sorted(x) for k, x in sorted(v.items())},
                        "perde": sorted(set().union(*v.values())) if v else []})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--dias", type=float, default=1, help="so prazos de N dias ou mais (padrao 1)")
    ap.add_argument("--todos", action="store_true", help="mostra tambem os que vencem sem perda visivel")
    o = ap.parse_args(argv)
    if not (o.jogo / "chitin.key").is_file():
        print("SEM PROVA: nao e pasta de jogo:", o.jogo)
        return 2
    t = tabela(*levantar(Leitor(o.jogo)), o.dias)
    if not t:
        print("SEM PROVA: nenhum prazo lido")
        return 2
    if o.json:
        o.json.write_text(json.dumps(t, ensure_ascii=False, indent=1))
    for x in t:
        if x["perde"] or o.todos:
            onde = [k for k, v in x["vence"].items() if v] or list(x["vence"])
            print(f"{x['prazo'][:28]:28} {'/'.join(f'{d:g}' for d in x['dias'])[:18]:18} {'+'.join(x['perde']) or '-':14} poe {x['poe'][0]}; vence {', '.join(onde[:3])}")
    print(f"{len(t)} prazos de {o.dias:g} dia(s) ou mais; {sum(bool(x['perde']) for x in t)} com perda visivel; {sum(not x['vence'] for x in t)} que ninguem confere")
    return 0


if __name__ == "__main__":
    sys.exit(main())
