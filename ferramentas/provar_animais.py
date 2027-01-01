#!/usr/bin/env python3
"""provar_animais.py - P154, numa COPIA: quantos animais cada invocacao do sacerdote chama de cada vez, contra o que o texto dela diz? (01/01/2027)

As quatro (Invocacao de Animal I, II e III, Conjurar Animais) usam o efeito 127 dentro de um .eff: um total de niveis (14, 28, 50, 80) sorteado numa tabela AniSum. A conta e do motor, nao se le no arquivo. Quatro lancamentos, um save depois de cada um; os bichos ficam e a conta e pela diferenca, ate o teto de 5 do motor
(as fichas entram na copia com nome de roteiro, so durante a prova, para serem contados: no save a ficha perde a 1a letra).
Uso: python3 ferramentas/provar_animais.py COPIA DESTINO [--magia sppr402,sppr501,sppr602,sppr604] [--partidas N] [--so-ler]     (~1,5 min por partida; pela eet-vaga.sh)
Saida 0 = todo lancamento veio dentro do que o texto diz; 1 = veio fora; 2 = faltou save ou nao saiu bicho nenhum: nao prova. Com varias magias vale a pior.
"""
import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_gatilhos_iwd as i  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

TETO = 5  # invocados ao mesmo tempo
E, VEZES = i.E, 4
MAGIAS = {"sppr402": ("anisum01", {2, 3}), "sppr501": ("anisum02", {1, 2, 3}), "sppr602": ("anisum03", {2, 3}), "sppr604": ("anisum04", {1, 2})}  # {magia: (tabela do sorteio, o que o texto promete)}


def bichos(tabela):
    """as fichas que a tabela AniSum sorteia"""
    return sorted({x.split()[1].lower() for x in tabela.decode("latin1").splitlines()[3:] if len(x.split()) > 1})


def fichas(copia, magias=("sppr402",)):
    out, l = {}, Leitor(copia)
    for n in sorted({n for m in magias for n in bichos(l.ler(MAGIAS[m][0], "2da"))}):
        b = bytearray(l.ler(n, "cre"))
        b[0x280:0x2A0] = b"uvbicho".ljust(32, b"\0")
        out[copia / f"override/{n}.cre"] = bytes(b)
    return out


def fases(magia="sppr402"):
    out = []
    for n in range(1, VEZES + 1):
        out += [(6000, E(f'ActionOverride(Player1,ReallyForceSpellRES("{magia.upper()}",Myself))')),
                (4000, E(f'SetGlobal("{i.pe.MARCA}","GLOBAL",{n})') + " " + E("SaveGame(1)") + f" uvLog('leva {n}')")]
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]


def contar(save):
    """{ficha: quantos} na area do jogador"""
    onde = i.ler(save, "")["onde"]
    return collections.Counter(a["ficha"] for a in i.ler(save, onde)["atores"] if a["interno"] == "uvbicho" and a["vivo"])  # pelo nome de roteiro: no save a ficha perde a 1a letra ("olfdisu", 01/01)


def por_lancamento(somas):
    """[quantos vieram em cada lancamento], pela diferenca: ninguem sai entre eles. None = bateu no TETO do motor, e o que faltou pode ser dele"""
    return [None if n >= TETO else n - antes for antes, n in zip([0, *somas], somas)]


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--magia", default="sppr402")
    a.add_argument("--partidas", type=int, default=2)
    a.add_argument("--so-ler", action="store_true")
    o = a.parse_args(argv)
    magias = o.magia.lower().split(",")
    if fora := set(magias) - set(MAGIAS):
        a.error(f"nao conheco {sorted(fora)}; sei {sorted(MAGIAS)}")
    casos = {f"{m}-p{n}": m for m in magias for n in range(1, o.partidas + 1)}
    if not o.so_ler:
        saiu = p.rodar(o.copia, o.destino, {c: fases(m) for c, m in casos.items()}, {c: f"log:UVREF.leva.1 foto:um {p.FIM} {p.FIM} saves:s,4 foto:fim" for c in casos}, juntos=1,
                       ganchos=i.pe.GANCHOS, extra=i.pe.AJUDA + i.ULTIMA, postos=fichas(o.copia, magias))
        for c, z in saiu.items():
            print(*(f"{c}: {x}" for x in z if x.startswith("ERRO")), sep="\n", end="")
    return max(julgar(o.destino, m, [c for c, x in casos.items() if x == m]) for m in magias)


def julgar(destino, magia, casos):
    total, falta, texto = [], 0, MAGIAS[magia][1]
    for c in casos:
        vistos = []
        for n in range(1, VEZES + 1):
            s = i.pe.do_bloco(destino / c / "s", n)
            if s is None:
                falta += 1
                break  # sem o save do meio a diferenca nao diz nada
            vistos.append(contar(s))
        for n, (x, veio) in enumerate(zip(vistos, por_lancamento([sum(x.values()) for x in vistos])), 1):
            print(f"{c} lancamento {n}: vieram {'? (teto)' if veio is None else veio}, na area {dict(x)}")
            total += [] if veio is None else [veio]
    if falta or not total or not all(total):
        print(f"{magia} SEM PROVA: {falta} save(s) faltando, {total.count(0)} lancamento(s) sem bicho")
        return 2
    print(f"{magia}: vieram {dict(sorted(collections.Counter(total).items()))} (quantos: vezes); o texto diz {sorted(texto)}")
    return int(not set(total) <= texto)


if __name__ == "__main__":
    sys.exit(main())
