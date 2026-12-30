#!/usr/bin/env python3
"""provar_defesa_por_tipo.py - P310, em partida, numa COPIA: contra que resistencia o motor conta a bala de funda, a flecha e o virote.

Um guerreiro atira em alvos parados, um de cada vez; cada alvo e imune a UM tipo de dano so, e a vida de todos sai do save:
  bala (com o 2390): nada em quem e imune a esmagamento, fere quem e imune a projetil     flecha e virote: nada em quem e imune a projetil, ferem quem e imune a perfuracao
A segunda linha e o motivo do 2390 mexer na ficha do monstro, e nao na flecha. A bala corrigida entra na copia so durante a partida: nao precisa do 2390 instalado.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_defesa_por_tipo.py COPIA DESTINO --base SAVE --equipe SAVE [--ms 15000] [--so-comparar]     (~3 min)
Saida 0 = como a regra; 1 = diferente; 2 = a partida nao acabou.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_arremesso_luta as luta  # noqa: E402
from defesa_por_tipo import BALA, ESMAGAMENTO, PROJETIL  # noqa: E402

pn, p, v = luta.pn, luta.p, luta.v
IMUNE = {"esm": (0x61,), "perf": (0x62,), "dist": (0x63,), "dist e esm": (0x63, 0x61)}  # o ultimo separa a flecha do soco: na troca de arma o guerreiro bate de mao vazia (30/12)
# (tipo do provar_arremesso_luta, imune a, tem de ferir)
CASOS = (("b", "esm", False), ("b", "dist", True), ("f", "dist e esm", False), ("f", "dist", False), ("f", "perf", True), ("v", "dist", False), ("v", "perf", True))


def lista():
    return [(f"uvdt{i:02d}", t, c, luta.TIPOS[t][1]) for i, (t, c, _) in enumerate(CASOS)]


def ficha_alvo(l, nome, caso):
    b = bytearray(luta.ficha_alvo(l, nome, "comum", ""))
    for o in range(0x60, 0x64):
        b[o] = 0
    for o in IMUNE[caso]:
        b[o] = 100
    return bytes(b)


def bala_certa(d):
    """a mesma troca do 2390"""
    d = bytearray(d)
    assert struct.unpack_from("<H", d, 0x1C)[0] == BALA
    o, q = struct.unpack_from("<IH", d, 0x64)
    for i in range(q):
        if struct.unpack_from("<H", d, o + 56 * i + 0x1C)[0] == PROJETIL:
            struct.pack_into("<H", d, o + 56 * i + 0x1C, ESMAGAMENTO)
    return bytes(d)


def comparar(vida):
    tabela, ruim = [], []
    for (alvo, t, caso, item), (_, _, fere) in zip(lista(), CASOS):
        if alvo not in vida:
            ruim.append(f"SEM PROVA: {alvo} nao esta no save")
            continue
        dano = pn.VIDA - vida[alvo]
        tabela.append(f"{luta.TIPOS[t][0]:7} em imune a {caso:10} tirou {dano}")
        if (dano > 0) != fere:
            ruim.append(f"{luta.TIPOS[t][0]} em imune a {caso}: tirou {dano}, devia {'ferir' if fere else 'dar zero'}")
    return tabela, ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--ms", type=int, default=15000)
    a = ap.parse_args(argv)
    a.copia, tiros = a.copia.resolve(), lista()
    if not a.so_comparar:
        l = luta.gm.Leitor(a.copia)
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        base = a.destino / "base"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(a.base, base)
        gam, lutador = v.gam_de(base), bytearray(pn.ficha(molde, 2, (20, 0)))
        lutador[0x53] = 5  # ataques por rodada
        gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, lutador)])))
        bala = luta.TIPOS["b"][1]
        over = a.copia / "override"
        postos = {over / f"{n}.cre": ficha_alvo(l, n, c) for n, _t, c, _i in tiros} | {over / f"{bala}.itm": bala_certa(l.ler(bala, "itm"))} | p.quieto(a.copia)
        for x in p.rodar(a.copia, a.destino, {"luta": luta.fases(tiros, a.ms)}, {"luta": luta.passos(tiros)}, base=base, prazo=900, postos=postos)["luta"]:
            if x.startswith(("ERRO", "nao")):
                print(x)
    ss = pn.lidos(a.destino / "luta")
    if not ss:
        print("SEM PROVA: a partida nao acabou")
        return 2
    tabela, ruim = comparar({n: struct.unpack_from("<H", f, 0x24)[0] for n, f in ss[-1][2]})
    print(*tabela, *(ruim or ["bala = esmagamento; flecha e virote = projetil"]), sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
