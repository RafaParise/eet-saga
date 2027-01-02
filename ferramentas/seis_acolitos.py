#!/usr/bin/env python3
"""seis_acolitos.py JOGO - P31 e P87, componente 2950: o Trono de Ferro tem os SEIS acolitos de Sarevok do jogo original? (so le, 01/01/2027, decisao do Rafael)

O 7230 do Stratagems cria mais dois no 5o andar (BG0615) e troca quatro falas de seis para oito. Aqui: nenhum roteiro cria os dois, e as quatro falas sao as do jogo.
Saida 0 = seis; 1 = ha acolito a mais ou fala trocada; 2 = o jogo nao tem o Trono de Ferro.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROTEIRO, A_MAIS = "bg0615", (b"dw#c51", b"dw#c52")
FALAS = {("triado", 3): 220199, ("destus", 0): 220324, ("zhalim", 0): 217938, ("hafiz", 6): 218351}


def fala(b, i):
    n, o = struct.unpack_from("<II", b, 8)
    return struct.unpack_from("<I", b, o + 16 * i)[0] if i < n else None


def conferir(ler):
    """ler(nome, tipo) = bytes ou None. Devolve (ruins, tem o lugar?)"""
    r = ler(ROTEIRO, "bcs")
    if not r:
        return [], False
    ruim = [f"{ROTEIRO}.bcs ainda cria {x.decode().upper()}" for x in A_MAIS if x in r.lower()]
    for (n, i), certo in FALAS.items():
        b = ler(n, "dlg")
        tem = fala(b, i) if b else None
        if tem != certo:
            ruim.append(f"{n}.dlg, fala {i}: texto {tem}, devia ser {certo}")
    return ruim, True


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if len(a) != 1:
        print(__doc__)
        return 2
    from lojas_itens import Leitor
    ruim, ha = conferir(Leitor(Path(a[0])).ler)
    if not ha:
        print("sem prova: o jogo nao tem o bg0615.bcs")
        return 2
    print(*ruim or ["seis acolitos, e as quatro falas do jogo original"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
