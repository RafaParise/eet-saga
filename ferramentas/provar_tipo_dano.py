#!/usr/bin/env python3
"""provar_tipo_dano.py - P308, em partida, numa COPIA com o componente 2070: a arma arremessada a mao corta, esmaga ou perfura, e nao e mais "projetil".

Um guerreiro arremessa cada arma comum em dois ogros parados, de CA 10; a vida deles sai do save:
  livro:    100% de resistencia SO ao tipo do livro (tem de dar ZERO: o motor usa esse tipo)
  projetil: 100% de resistencia SO a projetil (tem de ferir: prova que a arma saiu da mao, e que o tipo velho nao vale mais)
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_tipo_dano.py COPIA DESTINO --base SAVE --equipe SAVE [--ms 15000] [--so-comparar]     (~4 min)
Saida 0 = tudo como o livro; 1 = diferente; 2 = a partida nao acabou. Numa copia SEM o 2070 tem de sair 1, com os dois casos trocados.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_magias_iwd2 as gm  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_arremesso_luta as al  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_volta as v  # noqa: E402

CORTE, ESMAGAMENTO, PERFURACAO, PROJETIL = 0x60, 0x61, 0x62, 0x63  # resistencias na ficha V1
ARMAS = {"a": ("dagg05", PERFURACAO), "x": ("ax1h04", CORTE), "m": ("bdhamm03", ESMAGAMENTO), "l": ("sper04", PERFURACAO), "d": ("dart01", PERFURACAO)}


def alvos():
    return [(f"uvtd{t}{k}", t, c, i) for t, (i, _r) in ARMAS.items() for k, c in enumerate(("livro", "projetil"))]


def ficha_alvo(l, nome, tipo, caso):
    b = bytearray(pn.alvo(l, "a"))
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    struct.pack_into("<6h", b, 0x46, 10, 10, 0, 0, 0, 0)  # CA 10, sem ajuste por tipo de arma
    b[ARMAS[tipo][1] if caso == "livro" else PROJETIL] = 100
    return bytes(b)


def comparar(vida, lista):
    tabela, ruim = [], []
    for alvo, _t, caso, item in lista:
        if alvo not in vida:
            ruim.append(f"SEM PROVA: {alvo} ({item}, {caso}) nao esta no save")
            continue
        dano = pn.VIDA - vida[alvo]
        tabela.append(f"{item:9} contra quem resiste a {caso:9} tirou {dano}")
        if (dano > 0) == (caso == "livro"):
            ruim.append(f"{item}, {caso}: tirou {dano}")
    return tabela, ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--ms", type=int, default=15000)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, lista = a.copia.resolve(), alvos()
    if not a.so_comparar:
        l = gm.Leitor(a.copia)
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        base = a.destino / "base"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(a.base, base)
        gam, lutador = v.gam_de(base), bytearray(pn.ficha(molde, 2, (20, 0)))
        lutador[0x53] = 5  # ataques por rodada
        gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, lutador)])))
        postos = {a.copia / f"override/{n}.cre": ficha_alvo(l, n, t, c) for n, t, c, _i in lista}
        try:
            for f, b in postos.items():
                f.write_bytes(b)
            for x in p.rodar(a.copia, a.destino, {"luta": al.fases(lista, a.ms)}, {"luta": al.passos(lista)}, base=base, prazo=900)["luta"]:
                if x.startswith(("ERRO", "nao")):
                    print(x)
        finally:
            for f in postos:
                f.unlink(missing_ok=True)
    ss = pn.lidos(a.destino / "luta")
    if not ss:
        print("SEM PROVA: a partida nao acabou")
        return 2
    tabela, ruim = comparar({n: struct.unpack_from("<H", f, 0x24)[0] for n, f in ss[-1][2]}, lista)
    print(*tabela, *(ruim or ["cada arma arremessada fere pelo tipo do livro, e nao como projetil"]), sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
