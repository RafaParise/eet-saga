#!/usr/bin/env python3
"""provar_municao.py - P295 a P298, numa COPIA: a municao de cada cor na arma, na hora de mirar, em fotos de rajada (pc-linux, 27/12/2026)

E o provar_golpes.py --arco --lados da EET com quatro municoes: o alvo muda de lado e a municao muda junto. A foto do provar_pacotes.py nao pega a mira, que dura uma fracao de segundo.
Uso: ~/.cache/eet-vaga.sh python3 provar_municao.py COPIA DESTINO --base SAVE --equipe SAVE --arma bow01 --municao arow01,arow04,arow08,arow15 [--lado 0..3]
     --lado: o alvo fica sempre no mesmo lado (0 direita, 1 baixo, 2 esquerda, 3 cima), para comparar so a cor
Saida 0 = as fotos sairam; a cor, so olhando: uma linha de seis fotos por municao em DESTINO/folha.png.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import provar_golpes as g  # noqa: E402


def opcao(argv, nome, padrao=None):
    if nome not in argv:
        return padrao
    i = argv.index(nome)
    argv.pop(i)
    return argv.pop(i)


def fases(arma, municoes, lado=None):
    E, EU = g.E, g.EU
    da = lambda i, onde, q: [(500, E(f'ActionOverride("{EU}",GiveItemCreate("{i}",Myself,{q},0,0))')), (700, E(f'ActionOverride("{EU}",XEquipItem("{i}",Myself,{onde},EQUIP))'))]  # noqa: E731
    out = g.fases_arco()[:1] + [(700, E(f'ActionOverride("{EU}",JumpToPoint([{g.CAMPO}]))')), g.fases_arco()[1]] + (da(arma, "SLOT_WEAPON", 1) if arma else [])
    lados = g.em_volta()
    for i, m in enumerate(municoes):
        antes = [(500, E(f'ActionOverride("{EU}",XEquipItem("{municoes[i - 1]}",Myself,-1,UNEQUIP))')), (500, E(f'ActionOverride("{EU}",DestroyItem("{municoes[i - 1]}"))'))] if i else []
        out += [*antes, *da(m, "SLOT_AMMO" if arma else "SLOT_WEAPON", 40), (900, E(f'ActionOverride("{g.ALVO}",JumpToPoint([{lados[i % 4 if lado is None else lado]}]))')),
                (900, E(f'ActionOverride("{EU}",AttackReevaluate(NearestEnemyOf(Myself),3000))')), (300, E(f"MoveViewPoint([{g.CAMPO}],INSTANT)")), (9000, f"uvLog('luta {i}.')")]
    return out + [(3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def main(argv):
    if not argv or "-h" in argv:
        print(__doc__)
        return 2
    arma, lado = opcao(argv, "--arma"), opcao(argv, "--lado")
    ms = opcao(argv, "--municao", "").split(",")
    if len(ms) != 4:
        sys.exit("--municao pede quatro nomes")
    g.fases_lados = lambda: fases(arma, ms, None if lado is None else int(lado))
    return g.main([*argv, "--arco", "--lados"])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
