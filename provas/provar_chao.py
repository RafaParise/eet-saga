#!/usr/bin/env python3
"""provar_chao.py - P82, numa COPIA: o item largado no chao continua la depois que a equipe sai da area e volta?

O UVT0 larga um item em BG2600, a equipe vai a BG2300 e volta. Uma partida, tres saves: largou, longe, voltou.
Uso: python3 provar_chao.py COPIA DESTINO [--so-comparar]      ~2 min
Saida 0 = a pilha esta nos tres; 1 = sumiu; 2 = sem prova
"""
import sys
from pathlib import Path
from types import SimpleNamespace

import provar_captura_morto as cm

p, r, v, ida = cm.cap.p, cm.cap.r, cm.cap.v, cm.ida
PARADAS, ITEM = ("largou", "longe", "voltou"), "MISC47"


def lua():
    ev = r.eval_
    salva = p.OLHA + ev("SaveGame(1)")
    fs = [(4000, ev(f'ActionOverride("UVT0",CreateItem("{ITEM}",1,0,0))')), (6000, ev(f'ActionOverride("UVT0",DropItem("{ITEM}",[1130.640]))')), (9000, salva),
          (15000, "game:SelectAll() uvC:MoveToArea('BG2300')"), (9000, salva), (15000, "game:SelectAll() uvC:MoveToArea('BG2600')"), (9000, salva), (1000, "uvLog('fim')")]
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fs) + "}\n"


def main(argv):
    pastas = [Path(x) for x in argv if not x.startswith("-")]
    if len(pastas) != 2:
        print(__doc__)
        return 2
    if "--so-comparar" not in argv:
        a = SimpleNamespace(copia=pastas[0], destino=pastas[1], base=ida.BASE, equipe=ida.equipe())
        p.jogar(a, lua(), (v.ABRE + "log:UVREF.fase.3[.] saves:largou,1 log:UVREF.fase.5[.] saves:longe,2 log:UVREF.fase.7[.] saves:voltou,3").split(), 5)
    cm.MARCA["UVT0"] = ITEM
    n = {}
    for x in PARADAS:
        s = v.ultimo(pastas[1] / "partida" / x)
        if not s:
            print("SEM PROVA: a partida nao chegou a", x)
            return 2
        n[x] = cm.ler(s)["chao"].get("BG2600", {}).get("UVT0", 0)
    print(n)
    if not n["largou"]:
        print("SEM PROVA: o item nao foi para o chao")
        return 2
    print("a pilha ficou no chao" if n["longe"] and n["voltou"] else "a pilha SUMIU ao sair da area")
    return int(not (n["longe"] and n["voltou"]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
