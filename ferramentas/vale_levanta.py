#!/usr/bin/env python3
"""vale_levanta.py - P283, componente 2900: no Icewind Dale o roteiro do mundo mexe na ficha de quem esta morto? (so le; univo-core, 01/01/2027)

Com um morto na equipe, o bloco que zera o SPECIFIC dos seis corria sem parar e a Levantar os Mortos nao o achava mais.
Uso: python3 vale_levanta.py JOGO
Le os blocos compilados dos tres roteiros do mundo. Saida 0 = todo bloco vivo que escreve SPECIFIC em PlayerN pede que PlayerN nao esteja morto e, se escreve NONE, poupa o 236; 1 = ha bloco ruim; 2 = falta roteiro.
"""
import re
import sys
from pathlib import Path

MORTO, ACAO = 0xFC0, b"157OB"
GATILHO = re.compile(rb'(?m)^TR\n(\d+) (-?\d+) (\d+) (-?\d+) -?\d+ "([^"]*)" "[^"]*" OB\n(?:-?\d+ ){7}(\d+) ')
ESCREVE = re.compile(rb'(?m)^157OB\n(?:-?\d+ ){7}(\d+) [^\n]*\nOB\n(?:-?\d+ ){7}(\d+) [^\n]*\nOB\n[^\n]*\n(-?\d+) ')
SPECIFICS, STATECHECK = 16413, 16439
MUNDO = ("baldur.bcs", "baldur25.bcs", "bdbaldur.bcs")  # o do Trono de Bhaal ficou de fora ate 01/01/2027


def ruins(b):
    """[(numero do bloco, PlayerN, o que falta)]"""
    out = []
    for i, x in enumerate(re.findall(rb"(?ms)^CR\nCO\n.*?^CO\nRS\n.*?^RS\nCR\n", b), 1):
        if ACAO not in x:
            continue
        g = [(int(t), int(a), int(nao), int(v), s, int(q)) for t, a, nao, v, s, q in GATILHO.findall(x)]
        if any(s == b"GLOBALUV_VALE_LEVANTA" for *_, s, _ in g):
            continue  # o bloco velho, que nunca mais corre
        for dono, quem, valor in ESCREVE.findall(x):
            p = int(dono) or int(quem)
            if not 21 <= p <= 26:
                continue
            uma_vez = any(s == b"LOCALSUVPODER" and v == 0 for _, _, _, v, s, _ in g)
            if not uma_vez and (STATECHECK, MORTO, 1, p) not in {(t, a, nao, q) for t, a, nao, _, _, q in g}:
                out.append((i, p - 20, "corre com ele morto"))
            if int(valor) == 0 and (SPECIFICS, 236, 1, p) not in {(t, a, nao, q) for t, a, nao, _, _, q in g}:
                out.append((i, p - 20, "apaga o 236 da Bodil"))
    return out


def main():
    ov = Path(sys.argv[1]) / "override"
    arqs = {f.name.lower(): f for f in ov.iterdir()} if ov.is_dir() else {}
    falta = [n for n in MUNDO if n not in arqs]
    if falta:
        print("falta", *falta)
        return 2
    r = [(n, *x) for n in MUNDO for x in ruins(arqs[n].read_bytes())]
    print(*[f"{n}, bloco {i}: Player{p}: {m}" for n, i, p, m in r] or ["nenhum roteiro do mundo mexe na ficha de um morto"], sep="\n")
    return int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
