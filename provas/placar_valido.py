#!/usr/bin/env python3
"""placar_valido.py: o placar das lutas solo lido luta por luta, somando pastas, so com as que valem. So le (01/01/2027: um placar guardado de lutas anuladas quase foi para a EET).

  python3 placar_valido.py PASTA...      cada PASTA tem LUTA-CLASSE-N/jogo.log

Vale: Legado dito pelo jogo, e o dano extra ligado: "semdobro 0" no registro ou, no registro antigo que nao o diz, a opcao em 0 (ou ausente) no Baldur.lua guardado ao lado. Sem nenhum dos dois, nao vale.
O Malavon (iwd1-meio) so vale com a marca FirstIwIHidden no registro: sem ela ele se desliga no meio da luta (achado pela EET: 4 vitorias do guerreiro eram disso).
V venceu, D morreu, T acabou o tempo, ? nao chegou ao fim. Saida: 0 tabela, 2 nenhuma luta que valha."""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from provar_chefes_armas import na_dificuldade

CLASSES = ("fighter", "monk", "thief", "beastmaster", "diviner")
NOME = re.compile(rf"(.+)-({'|'.join(CLASSES)})-\d+$")


def vale(log, lua, luta=""):
    if not na_dificuldade(log, True) or (luta == "iwd1-meio" and "FirstIwIHidden" not in log):
        return False
    if "semdobro" in log:
        return True
    return lua is not None and not re.search(r"'Suppress Extra Difficulty Damage'\s*,\s*'?[^0'\s]", lua)


def fim(log):
    return (re.findall(r"UVREF (VENCEU|DERROTA|TEMPO)", log) or ["?"])[-1][0]


def juntar(pastas):
    """({luta: {classe: Counter}}, quantas ficaram fora)"""
    t, fora = defaultdict(lambda: defaultdict(Counter)), 0
    for log in sorted(x for p in pastas for x in Path(p).glob("*/jogo.log")):
        m = NOME.match(log.parent.name)
        if not m:
            continue
        lua = log.with_name("Baldur.lua")
        texto = log.read_text(encoding="utf-8", errors="replace")
        if vale(texto, lua.read_text(encoding="utf-8", errors="replace") if lua.is_file() else None, m[1]):
            t[m[1]][m[2]][fim(texto)] += 1
        else:
            fora += 1
    return t, fora


def main(args):
    if not args:
        print(__doc__)
        return 3
    t, fora = juntar(args)
    print(f"{'luta':12}" + "".join(f"{c:>18}" for c in CLASSES))
    for luta in sorted(t):
        print(f"{luta:12}" + "".join(f"{(str(n['V']) + ' de ' + str(n.total()) + (' (' + ' '.join(f'{v}{k}' for k, v in sorted(n.items()) if k != 'V') + ')' if n.total() > n['V'] else '')) if (n := t[luta][c]) else '-':>18}" for c in CLASSES))
    print(f"fora por nao valer: {fora}")
    return 0 if t else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
