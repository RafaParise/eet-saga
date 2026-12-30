#!/usr/bin/env python3
"""gestos.py - P125: compila a biblioteca que mostra no corpo o que o personagem faz e carrega (gestos/gestos.c). O lancador a poe no jogo quando os desenhos estao instalados.

Uso: python3 ferramentas/gestos.py compilar [DESTINO.so]     (padrao ~/.cache/eet-convidados/gestos.so; so recompila se o .c mudou)
     python3 ferramentas/gestos.py conferir JOGO             saida 0 = toda arma que aparece na mao tem o desenho dela guardada, com 18 ciclos (32 nos corpos
                                                             antigos do BG1) e um quadro para cada quadro do corpo
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402

FONTE = Path(__file__).resolve().parent / "gestos" / "gestos.c"
SO = convidados.SO.with_name("gestos.so")
MARCA = "uvguard.txt"  # com ela no override o lancador liga a biblioteca


def compilar(destino=SO):
    return convidados.compilar(destino, FONTE)


def conferir(jogo):
    """[o que falta]"""
    import guardadas as g
    from mao_e_arma import molduras
    f = g.Fonte(jogo)
    p = next((x for x in (Path(jogo) / "override").iterdir() if x.name.lower() == MARCA), None)
    lista, ruim = set(p.read_text(encoding="ascii").split()) if p else set(), []
    filas = {}
    for alt, letras, _ in g.pares(f):
        n = alt + letras
        if n not in lista or n + "GD" not in f.nomes:
            m1 = ("G1", "A1", "A2", "A3", "A4")
            if g.reta([x[:2] for m in m1 if (x := f.le(n + m))], [{}] * len(m1)):
                ruim.append(f"{n}: sem o desenho guardado")
            continue
        if alt not in filas:
            filas[alt] = [len(x) for x in f.fila(alt)[0]]
        c = molduras(f.j.pega(n + "GD", g.BAM))[1]
        k = len(filas[alt])
        if len(c) != 2 * k or any(sorted((len(c[d]), len(c[k + d]))) != [0, filas[alt][d]] for d in range(k)):
            ruim.append(f"{n}GD: ciclos errados")
    return ruim


def main(a):
    if a[:1] == ["compilar"]:
        so = compilar(Path(a[1])) if len(a) > 1 else compilar()
        print(so or "sem gcc")
        return 0 if so else 1
    if len(a) == 2 and a[0] == "conferir":
        r = conferir(a[1])
        print("\n".join(r[:20]))
        print(f"{len(r)} arma(s) sem o desenho dela guardada")
        return 1 if r else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
