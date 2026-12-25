#!/usr/bin/env python3
"""Lista e classifica as falas em que alguem SAI da equipe (LeaveParty) nos dialogos decompilados (.d do WeiDU).

So le. Uso: saidas_da_equipe.py PASTA_COM_D [--classe inimigo] [--quem VICONI] [--json]
Classes: inimigo, morre, volta (muda de lugar e espera), espera (fica no lugar, com dialogo), cena, vai-embora, some.
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

ESTADO = re.compile(r"^IF (?:WEIGHT #-?\d+\s*)?(?:/\*.*?\*/\s*)?~([^~]*)~ THEN BEGIN (\S+)", re.S | re.M)
TRANS = re.compile(r"^  (?:IF ~(.*?)~ THEN|\+\+|\+ ~(.*?)~ \+)(.*?)(?=^  (?:IF ~|\+)|^END|\Z)", re.S | re.M)
DO = re.compile(r"\bDO ~(.*?)~", re.S)
SAI = re.compile(r'(?:ActionOverride\("?([^",]+)"?,\s*)?LeaveParty\(\)', re.I)


def classe(acoes):
    a = acoes.lower()
    if re.search(r"\benemy\(\)|\battack\w*\(|changeenemyally\(\w+,enemy\)", a):
        return "inimigo"
    if re.search(r"\bkill\(|\bdie\(\)", a):
        return "morre"
    if re.search(r"escapeareamove\(|movebetweenareas\w*\(|moveglobal\w*\(", a):
        return "volta"
    if re.search(r"escapearea\w*\(", a):
        return "vai-embora"
    if re.search(r"destroyself\(\)", a):
        return "some"
    if re.search(r"startcutscene\w*\(", a):
        return "cena"
    return "espera"


def ler(texto, arquivo):
    """Uma linha por LeaveParty: arquivo, estado, quem sai (None = quem fala), classe, gatilhos e acoes."""
    m = list(ESTADO.finditer(texto))
    for i, e in enumerate(m):
        corpo = texto[e.end():m[i + 1].start() if i + 1 < len(m) else len(texto)]
        for n, t in enumerate(TRANS.finditer(corpo)):
            for d in DO.finditer(t.group(3)):
                ac = re.sub(r"\s*\n\s*", " ", d.group(1)).strip()
                for s in SAI.finditer(ac):
                    yield dict(arquivo=arquivo, estado=e.group(2), trans=n, quem=s.group(1), classe=classe(ac),
                               gatilho=" ".join(e.group(1).split()), cond=" ".join((t.group(1) or t.group(2) or "").split()),
                               acoes=ac)


def pasta(p):
    for f in sorted(Path(p).iterdir()):
        if f.suffix.lower() == ".d":
            yield from ler(f.read_text(encoding="utf-8", errors="replace"), f.stem.upper())


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("pasta"); a.add_argument("--classe"); a.add_argument("--quem"); a.add_argument("--json", action="store_true")
    a = a.parse_args(argv)
    if not Path(a.pasta).is_dir():
        print("pasta nao existe:", a.pasta, file=sys.stderr); return 2
    r = [x for x in pasta(a.pasta) if (not a.classe or x["classe"] == a.classe)
         and (not a.quem or a.quem.upper() in x["arquivo"])]
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1)); return 0
    if a.classe or a.quem:
        for x in r:
            print(f"{x['arquivo']}:{x['estado']}.{x['trans']} [{x['classe']}] {x['quem'] or 'quem fala'} | {x['acoes']}")
    t = collections.Counter(x["classe"] for x in r)
    print(len(r), "saidas:", ", ".join(f"{k} {v}" for k, v in t.most_common()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
