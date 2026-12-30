#!/usr/bin/env python3
"""provar_municao.py - P295 a P298, numa COPIA: a municao de cada cor na arma, na hora de mirar, em fotos de rajada (pc-linux, 27/12/2026)

E o provar_golpes.py --arco --lados da EET com quatro municoes: o alvo muda de lado e a municao muda junto. A foto do provar_pacotes.py nao pega a mira, que dura uma fracao de segundo.
Uso: ~/.cache/eet-vaga.sh python3 provar_municao.py COPIA DESTINO --base SAVE --equipe SAVE --arma bow01 --municao arow01,arow04,arow08,arow15 [--lado 0..3] [--devagar] [--longe PONTOS]
     --devagar: o tiro de cada municao voa a passo de tartaruga enquanto a prova roda (o .pro volta ao que era no fim): sem isso a adaga e o dardo cruzam o quadro entre duas fotos
     --longe: distancia do alvo (de fabrica 70): para o tiro que nao tem .pro e nao se deixa frear
     --lado: o alvo fica sempre no mesmo lado (0 direita, 1 baixo, 2 esquerda, 3 cima), para comparar so a cor
Saida 0 = as fotos sairam; a cor, so olhando: uma linha de seis fotos por municao em DESTINO/folha.png.
"""
import struct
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


def fases(arma, municoes, lado=None, longe=70):
    E, EU = g.E, g.EU
    da = lambda i, onde, q: [(500, E(f'ActionOverride("{EU}",GiveItemCreate("{i}",Myself,{q},0,0))')), (700, E(f'ActionOverride("{EU}",XEquipItem("{i}",Myself,{onde},EQUIP))'))]  # noqa: E731
    out = g.fases_arco()[:1] + [(700, E(f'ActionOverride("{EU}",JumpToPoint([{g.CAMPO}]))')), g.fases_arco()[1]] + (da(arma, "SLOT_WEAPON", 1) if arma else [])
    lados = g.em_volta(longe, longe * 55 // 70)
    for i, m in enumerate(municoes):
        antes = [(500, E(f'ActionOverride("{EU}",XEquipItem("{municoes[i - 1]}",Myself,-1,UNEQUIP))')), (500, E(f'ActionOverride("{EU}",DestroyItem("{municoes[i - 1]}"))'))] if i else []
        out += [*antes, *da(m, "SLOT_AMMO" if arma else "SLOT_WEAPON", 40), (900, E(f'ActionOverride("{g.ALVO}",JumpToPoint([{lados[i % 4 if lado is None else lado]}]))')),
                (900, E(f'ActionOverride("{EU}",AttackReevaluate(NearestEnemyOf(Myself),3000))')), (300, E(f"MoveViewPoint([{g.CAMPO}],INSTANT)")), (9000, f"uvLog('luta {i}.')")]
    return out + [(3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def devagar(copia, itens, passo=2):
    """{arquivo: bytes de antes, ou None} dos .pro que os itens usam, ja com a velocidade trocada (0x0A; o comum e 20)"""
    import flecha_na_cor as f  # noqa: PLC0415
    j = f.cb.Jogo(copia, f.EET)
    ids, antes = f.projeteis(j), {}
    for n in itens:
        b = j.pega(n.upper(), f.cb.ITM)
        oa, na = struct.unpack_from("<IH", b, 0x64)
        for t in {struct.unpack_from("<H", b, oa + 56 * i + 0x2A)[0] for i in range(na) if b[oa + 56 * i] == 2 or b[0x1C] in (5, 14, 31)}:
            nome = ids.get(t)
            q = j.k.ov.get(f"{nome}.PRO")
            if not nome or not q and (nome, f.PRO) not in j.k.r:
                print(f"{n}: o tiro {t} nao tem arquivo, voa na velocidade dele")
                continue
            onde = q or copia / f"override/{nome.lower()}.pro"
            if onde in antes:
                continue
            antes[onde] = q.read_bytes() if q else None
            onde.write_bytes(mais_lento(antes[onde] or j.k.ler(nome, f.PRO), passo))
    return antes


def existe(copia, item):
    import flecha_na_cor as f  # noqa: PLC0415
    j = f.cb.Jogo(copia, f.EET)
    return (item.upper(), f.cb.ITM) in j.k.r or f"{item.upper()}.ITM" in j.k.ov


def mais_lento(pro, passo):
    return pro[:0x0A] + struct.pack("<H", passo) + pro[0x0C:]


def main(argv):
    if not argv or "-h" in argv:
        print(__doc__)
        return 2
    lento = "--devagar" in argv and not argv.remove("--devagar")
    arma, lado = opcao(argv, "--arma"), opcao(argv, "--lado")
    longe = int(opcao(argv, "--longe", "70"))
    ms = opcao(argv, "--municao", "").split(",")
    if len(ms) != 4:
        sys.exit("--municao pede quatro nomes")
    g.fases_lados = lambda: fases(arma, ms, None if lado is None else int(lado), longe)
    j = [n for n in [*ms, *([arma] if arma else [])] if not existe(Path(argv[0]).resolve(), n)]
    if j and "--so-folha" not in argv:
        sys.exit(f"item que nao existe nesta copia: {' '.join(j)}")  # 27/12: funda com nome errado, e a prova saiu 0 com a pessoa dando socos
    antes = devagar(Path(argv[0]).resolve(), ms) if lento else {}
    try:
        return g.main([*argv, "--arco", "--lados"])
    finally:
        for onde, b in antes.items():
            onde.unlink() if b is None else onde.write_bytes(b)


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main, sys.argv[1:]))
