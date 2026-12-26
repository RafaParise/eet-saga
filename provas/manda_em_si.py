#!/usr/bin/env python3
"""manda_em_si.py - SUSPEITOS: despedida em que a fila de acoes pode parar no LeaveParty de quem fala (univo-core, 26/12/2026). So leitura.

Visto em partida pela EET (MINSCJ 318 e 366): dali em diante perde-se TUDO, ate a ordem dada a outra pessoa. Mandar em si mesmo por ActionOverride, sozinho, NAO falha:
LeaveParty a si mesmo seguido de Enemy, como no jogo original, funciona. Suspeita e a saida com:
  antes   outra ordem a si mesmo (ActionOverride no proprio nome) ANTES do LeaveParty a si mesmo. Causa provavel, nao provada: ChangeAIScript antes de sair
  duas    LeaveParty por ActionOverride a si mesmo E LeaveParty() direto na mesma fila
Quem fala = a criatura cuja ficha usa a conversa, ou o companheiro dono dela (INTERDIA, PDIALOG). Fala emprestada de outro (EXTERN) pode escapar.
Uso: python3 manda_em_si.py JOGO [--md ARQUIVO]      ~10 s.  Saida 0 = leu; 2 = nao leu nada
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

import corrente_capitulos


def acoes(dlg):
    """[[linha de acao]] de cada saida que faz alguma coisa"""
    o, n = struct.unpack_from("<II", dlg, 0x28)
    out = []
    for i in range(min(n, max(0, len(dlg) - o) // 8)):
        a, t = struct.unpack_from("<II", dlg, o + 8 * i)
        out.append([x.strip() for x in dlg[a:a + t].decode("latin1").splitlines() if x.strip()])
    return out


def suspeita(linhas, donos):
    """(motivo, a ordem que levanta a suspeita, [do LeaveParty em diante]) ou None"""
    si = [(i, m[2]) for i, x in enumerate(linhas) if (m := re.match(r'(?i)ActionOverride\("([^"]+)",(.*)', x)) and m[1].lower().replace(" ", "") in donos]
    sai = next((i for i, x in si if re.match(r"(?i)LeaveParty\(", x)), None)
    if sai is None:
        return None
    antes = [i for i, _ in si if i < sai]
    if antes:
        muda = next((i for i in antes if "changeaiscript" in linhas[i].lower()), antes[0])
        return "antes", linhas[muda], linhas[sai:]
    if direto := [i for i, x in enumerate(linhas) if re.match(r"(?i)LeaveParty\(", x)]:
        return "duas", linhas[direto[0]], linhas[min(sai, direto[0]):]
    return None


def donos(s):
    out = collections.defaultdict(set)
    t = lambda b: b.split(b"\0")[0].decode("latin1").lower().replace(" ", "")  # noqa: E731
    for d in s.d["cre"].values():
        if d[:4] == b"CRE " and t(d[0x280:0x2A0]) not in ("", "none") and t(d[0x2CC:0x2D4]) not in ("", "none"):
            out[t(d[0x2CC:0x2D4])].add(t(d[0x280:0x2A0]))
    for tab in ("interdia", "pdialog"):
        for p in map(str.split, s.ler(tab, "2da").decode("latin1").lower().splitlines()):
            for g in p[1:]:
                out[g].add(p[0])
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--md", type=Path)
    o = a.parse_args(argv)
    s = corrente_capitulos.Saga(o.jogo.resolve())
    quem = donos(s)
    r = [(n, *z) for n, d in sorted(s.d["dlg"].items()) if d[:4] == b"DLG " and quem.get(n) for l in acoes(d) if (z := suspeita(l, quem[n]))]
    linhas = [f"| {n} | {q} | `{x}` | `{' '.join(resto)[:300]}` |" for n, q, x, resto in r]
    print(*linhas, sep="\n")
    print(f"{len(r)} saidas suspeitas em {len({n for n, *_ in r})} conversas")
    if o.md:
        o.md.write_text("# Suspeitos: despedida em que a fila pode parar no LeaveParty (26/12/2026)\n\nOnde olhar, não o que está quebrado. Regra vista em partida pela EET (MINSCJ 318 e 366); o motivo está no topo de `manda_em_si.py`, que faz esta lista.\n\n"
                        "| Conversa | Motivo | Ordem | O que se perderia |\n|---|---|---|---|\n" + "\n".join(linhas) + "\n", encoding="utf-8")
    return 0 if s.d["dlg"] else 2


if __name__ == "__main__":
    sys.exit(main())
