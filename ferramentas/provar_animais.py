#!/usr/bin/env python3
"""provar_animais.py - P154, numa COPIA: quantos animais a Invocacao de Animal I (SPPR402) chama de cada vez? O texto diz 2 ou 3. (01/01/2027)

O efeito (127) pede 14 niveis sorteados entre o lobo (4) e o cao (2): a conta e do motor, nao se le no arquivo. Quatro lancamentos, um save depois de cada um, os bichos tirados entre eles
(as fichas entram na copia com nome de roteiro, so durante a prova, para a ordem de sair chegar neles).
Uso: python3 ferramentas/provar_animais.py COPIA DESTINO [--partidas N] [--so-ler]     (~1,5 min por partida; pela eet-vaga.sh)
Saida 0 = todo lancamento veio dentro do que o texto diz; 1 = veio fora; 2 = faltou save ou nao saiu bicho nenhum: nao prova.
"""
import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_gatilhos_iwd as i  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, BICHOS, VEZES, TEXTO = i.E, ("wolfdisu", "dogwasu"), 4, {2, 3}


def fichas(copia):
    out = {}
    for n in BICHOS:
        b = bytearray(Leitor(copia).ler(n, "cre"))
        b[0x280:0x2A0] = b"uvbicho".ljust(32, b"\0")
        out[copia / f"override/{n}.cre"] = bytes(b)
    return out


def fases():
    out = []
    for n in range(1, VEZES + 1):
        out += [(6000, E('ActionOverride(Player1,ReallyForceSpellRES("SPPR402",Myself))')),
                (4000, E(f'SetGlobal("{i.pe.MARCA}","GLOBAL",{n})') + " " + E("SaveGame(1)") + f" uvLog('leva {n}')")]
        out += [(250, E('ActionOverride("uvbicho",DestroySelf())'))] * 9
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]


def contar(save):
    """{ficha: quantos} na area do jogador"""
    onde = i.ler(save, "")["onde"]
    return collections.Counter(a["ficha"] for a in i.ler(save, onde)["atores"] if a["ficha"] in BICHOS and a["vivo"])


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--partidas", type=int, default=2)
    a.add_argument("--so-ler", action="store_true")
    o = a.parse_args(argv)
    casos = [f"p{n}" for n in range(1, o.partidas + 1)]
    if not o.so_ler:
        saiu = p.rodar(o.copia, o.destino, {c: fases() for c in casos}, {c: f"log:UVREF.leva.1 foto:um {p.FIM} {p.FIM} saves:s,4 foto:fim" for c in casos}, juntos=1,
                       ganchos=i.pe.GANCHOS, extra=i.pe.AJUDA + i.ULTIMA, postos=fichas(o.copia))
        for c, z in saiu.items():
            print(*(f"{c}: {x}" for x in z if x.startswith("ERRO")), sep="\n", end="")
    vistos, falta = [], 0
    for c in casos:
        for n in range(1, VEZES + 1):
            s = i.pe.do_bloco(o.destino / c / "s", n)
            if s is None:
                falta += 1
                continue
            vistos.append(contar(s))
            print(f"{c} lancamento {n}: {sum(vistos[-1].values())} {dict(vistos[-1])}")
    total = [sum(x.values()) for x in vistos]
    if falta or not total or not all(total):
        print(f"SEM PROVA: {falta} save(s) faltando, {total.count(0)} lancamento(s) sem bicho")
        return 2
    print(f"vieram de {min(total)} a {max(total)}; o texto diz {sorted(TEXTO)}")
    return int(not set(total) <= TEXTO)


if __name__ == "__main__":
    sys.exit(main())
