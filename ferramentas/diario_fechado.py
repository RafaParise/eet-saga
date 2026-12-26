#!/usr/bin/env python3
"""diario_fechado.py - P87: conversa que acaba uma missão continua fechando o diário dela. Só lê (26/12/2026).

  python3 ferramentas/diario_fechado.py JOGO                 os finais das conversas conhecidas (componente 1420)
  python3 ferramentas/diario_fechado.py JOGO --ler P87.json  e procura outras no despejo do historia_intacta.py --json

Saída 0 = todo final fecha as anotações que o original fechava, e nenhuma conversa fora das conhecidas perdeu o fecho.
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from historia_intacta import Jogo  # noqa: E402

ILHA = """226940 226941 226942 226943 226951 226952 226953 227023 227024 227025 227053 227072 227191 227196 227197 227228 227229 227230 227252 227265 227266 227438 227456 227457""".split()
FINAIS = [  # (conversa, ação que marca o final, o que ele tem de fazer com o diário, menor número de finais)
    ("KAISH2", "Enemy()", [f"EraseJournalEntry({i})" for i in ILHA], 8),
    ("*", 'SetGlobal("DMWWNoKillKaishas","GLOBAL",1)', [f"EraseJournalEntry({i})" for i in ILHA], 1),
    ("PPBODHI4", 'SetGlobal("AsylumPlot","GLOBAL",41)', ["EraseJournalEntry(96655)", "AddJournalEntry(96655,QUEST_DONE)", "AddJournalEntry(96656,QUEST)"], 9),
]
CONHECIDAS = {"KAISH2.DLG": "1420", "PPBODHI4.DLG": "1420", "C6ELHAN2.DLG": "o Lanthorn passou a anotação para a fala anterior (estado 46): nada se perde"}


def acoes(b):
    """[(estado, resposta, ação)] de um .dlg"""
    ns, os_, _nt, ot, _og, _ng, _ott, _ntt, oa, _na = struct.unpack_from("<10I", b, 8)
    out = []
    for s in range(ns):
        de, n = struct.unpack_from("<II", b, os_ + 16 * s + 4)
        for k in range(de, de + n):
            fl, _tx, _jr, _tg, ac = struct.unpack_from("<5I", b, ot + 32 * k)
            if fl & 4:
                o, tam = struct.unpack_from("<II", b, oa + 8 * ac)
                out.append((s, k - de, b[o:o + tam].decode("latin1")))
    return out


def abertos(todas, marca, exige):
    """(finais com a marca, [(estado, resposta, o que falta)])"""
    fins = [(s, k, a) for s, k, a in todas if marca in a]
    return len(fins), [(s, k, f) for s, k, a in fins if (f := [x for x in exige if x not in a])]


def fecho_perdido(achados):
    """{conversa: mod} em que uma ação original com apagar ou dar por feita uma anotação sumiu, no despejo do historia_intacta"""
    rx = re.compile(r"EraseJournalEntry\((\d+)\)|AddJournalEntry\((\d+),QUEST(?:_DONE)?\)")
    notas = lambda t: {m.group(0) for m in rx.finditer(str(t))}  # noqa: E731
    return {x[2]: mod for mod, lista in achados.items() for x in lista if notas(x[4]) - notas(x[5] if len(x) > 5 else "")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--ler", type=Path)
    o = ap.parse_args(argv)
    j = Jogo(o.jogo)
    ruins = 0
    for conversa, marca, exige, menor in FINAIS:
        nomes = [f"{conversa}.DLG"] if conversa != "*" else [n for n in j.nomes("DLG") if n in j.solto and marca.encode() in j.solto[n].read_bytes()]
        total = 0
        for n in nomes:
            b = j.solto[n].read_bytes() if n in j.solto else j.do_bif(n)
            quantos, falta = abertos(acoes(b), marca, exige) if b else (0, [])
            total += quantos
            for s, k, f in falta:
                ruins += 1
                print(f"ABERTO {n} estado {s}, resposta {k}: faltam {len(f)} de {len(exige)} ({f[0]}...)")
        if total < menor:
            ruins += 1
            print(f"SEM PROVA {conversa}: {total} finais com {marca}, esperava {menor} ou mais")
        else:
            print(f"{conversa}: {total} finais lidos em {len(nomes)} conversa(s)")
    if o.ler:
        for n, mod in sorted(fecho_perdido(json.loads(o.ler.read_text(encoding="utf-8"))["achados"]).items()):
            print(("conhecida" if n in CONHECIDAS else "NOVA     "), n, mod, CONHECIDAS.get(n, ""))
            ruins += n not in CONHECIDAS
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
