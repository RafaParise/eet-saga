#!/usr/bin/env python3
"""gestos.py - P125, P185, P186 e P356: compila a biblioteca que mostra no corpo o que o personagem faz e carrega (gestos/gestos.c). O lancador a poe no jogo quando os desenhos estao instalados.

Uso: python3 ferramentas/gestos.py compilar [DESTINO.so]     (padrao ~/.cache/eet-convidados/gestos.so; so recompila se o .c mudou)
     python3 ferramentas/gestos.py montar JOGO SAIDA         tudo que o componente 2380 instala: as armas guardadas (guardadas.py) e os objetos na mao (usadas.py); uns 3 min
     python3 ferramentas/gestos.py conferir JOGO             saida 0 = toda arma e todo escudo que aparece na mao tem o desenho dela guardada, com 18 ciclos (32 nos corpos
                                                             antigos do BG1) e um quadro para cada quadro do corpo; e todo item que se usa tem o objeto dele (usadas.py)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402

FONTE = Path(__file__).resolve().parent / "gestos" / "gestos.c"
SO = convidados.SO.with_name("gestos.so")
MARCA = "uvguard.txt"  # com ela no override o lancador liga a biblioteca
SOPROS = "uvsopro.txt"
VIRAM_SOPRO = {"IDIN971", "IWIN971"}  # o do lobo do inverno: o 2500, que entra depois da lista, lhe da o nome de Sopro Gelido (leva 14, 30/12)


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
    for alt, letras, lugar in g.pares(f):
        n = alt + letras
        if n not in lista or n + "GD" not in f.nomes:
            if f.faz(alt, letras, lugar):
                ruim.append(f"{n}: sem o desenho guardado")
            continue
        if alt not in filas:
            filas[alt] = [len(x) for x in f.fila(alt)[0]]
        c = molduras(f.j.pega(n + "GD", g.BAM))[1]
        k = len(filas[alt])
        if len(c) != 2 * k or any(sorted((len(c[d]), len(c[k + d]))) != [0, filas[alt][d]] for d in range(k)):
            ruim.append(f"{n}GD: ciclos errados")
    return ruim


def sopros(jogo):
    """P353: as magias e poderes que sao um sopro, pelo nome no jogo (os do discipulo de dragao, os dos itens e os das criaturas): a biblioteca faz quem os solta soprar"""
    from lojas_itens import Leitor
    l, out = Leitor(Path(jogo)), []
    for n in l.nomes("spl"):
        b = l.ler(n, "spl") or b""
        if len(b) >= 0x72 and re.match(r"(arma de )?sopro\b", l.txt(int.from_bytes(b[8:12], "little", signed=True)).lower()) or b and n.upper() in VIRAM_SOPRO:
            out.append(n.upper())
    return sorted(out)


def sopros_conferir(jogo):
    p = next((x for x in (Path(jogo) / "override").iterdir() if x.name.lower() == SOPROS), None)
    tem, certo = set(p.read_text(encoding="ascii").split()) if p else set(), set(sopros(jogo))
    return [f"{n}: sopro {'fora da' if n in certo else 'a mais na'} {SOPROS}" for n in sorted(tem ^ certo)] or ([] if certo else ["nenhum sopro no jogo"])


def montar(jogo, saida):
    """0 = tudo gerado em SAIDA (quem instala a esvazia antes)"""
    import guardadas
    import rastro_do_elemento as rastro
    import usadas
    Path(saida).mkdir(parents=True, exist_ok=True)
    r = guardadas.main(["montar", str(jogo), str(saida)]) or usadas.main(["montar", str(jogo), str(saida)]) or rastro.montar(jogo, saida)
    if not r:
        (Path(saida) / SOPROS).write_text("".join(n + "\n" for n in sopros(jogo)), encoding="ascii")
    return r


def main(a):
    if len(a) == 3 and a[0] == "montar":
        return montar(a[1], a[2])
    if a[:1] == ["compilar"]:
        so = compilar(Path(a[1])) if len(a) > 1 else compilar()
        print(so or "sem gcc")
        return 0 if so else 1
    if len(a) == 2 and a[0] == "conferir":
        import rastro_do_elemento as rastro
        import usadas
        r = conferir(a[1]) + usadas.conferir(a[1]) + rastro.conferir(a[1]) + sopros_conferir(a[1])
        print("\n".join(r[:20]))
        print(f"{len(r)} falta(s): arma sem o desenho dela guardada ou objeto de usar com a mao, ou figura do rastro do elemento")
        return 1 if r else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
