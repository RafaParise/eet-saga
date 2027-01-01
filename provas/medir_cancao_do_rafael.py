#!/usr/bin/env python3
"""medir_cancao_do_rafael.py - quanto rende trocar a Canção de Ilivarra pela Canção das Espadas Cantantes (+1 acerto, +1 dano, sem medo, 5 rodadas, 1 por dia).

Só lê. A conta é a do medir_poderes_dos_seis.py e a do equipe_de_seis.py, da EET; aqui só muda a linha da canção, em três formas:
  hoje     a vida provisória de 25 pontos num aliado
  aliado   bônus no aliado em que rende mais
  equipe   bônus nos seis
"Sem medo" fica fora da conta, como lá. As 5 rodadas contam cheias (teto: a rodada em que ele canta também é paga por ele).
Depois, o que cada canção de bardo do kit dele já dá por arquivo (acerto, dano, armadura, ataque). A soma das duas em jogo NÃO se mede aqui:
a conta é linear, então somar daria o mesmo ganho por construção; quem responde é o motor, em partida.
Uso: medir_cancao_do_rafael.py JOGO [--niveis 3,5,10,20,30] [--bonus 1]     saída 0 = nenhuma forma passa da lei do equilíbrio; 1 = passa; 2 = não sei
"""
import argparse
import os
import sys
from pathlib import Path

EET = Path(os.environ.get("EET", Path.home() / "Projetos/Enhanced Edition Trilogy (EET)")) / "ferramentas"
sys.path.insert(0, str(EET))
NOME = "Cancao de Ilivarra"
DURA = 5


def ganho(time, lutas, rodadas, forma, e, bonus=1):
    """dano por rodada a mais, na média do dia"""
    cada = [e.com_cancao(m, (bonus, bonus, 0, 0))[0] - m["dano"] for m in time.values()]
    return (max(cada) if forma == "aliado" else sum(cada)) * min(DURA, rodadas) / (lutas * rodadas)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--niveis", default="3,5,10,20,30")
    ap.add_argument("--bonus", type=int, default=1, help="no acerto e no dano")
    o = ap.parse_args(argv)
    try:
        import equipe_de_seis as e
        import medir_poderes_dos_seis as mp
        j = e.abrir_jogo(o.jogo)
        quem = {mp.SEIS[q[0]]: q for q in j.classes() if q[0] in mp.SEIS}
    except (ImportError, OSError) as erro:
        print("não sei:", erro)
        return 2
    if len(quem) != 6:
        print("não sei: faltam classes no jogo")
        return 2
    velha, reais, cancoes = mp.poderes, {}, set()
    print("nível inim lutas |  canção sozinha, % da equipe       |  os 18 juntos, %")
    print("                 |  hoje aliado equipe  magia comum   |  hoje aliado equipe")
    for n in map(int, o.niveis.split(",")):
        for c in e.CENARIOS:
            time = {q: e.medir(j, k, n, c) for q, k in quem.items()}
            linha, todos = [], []
            for forma in ("hoje", "aliado", "equipe"):
                def nova(t, nivel, cen, forma=forma):
                    p = velha(t, nivel, cen)
                    if forma != "hoje" and NOME in p:
                        p[NOME] = ("Rafael", {**mp.NADA, "dano": ganho(t, cen[1], e.RODADAS, forma, e, o.bonus)})
                    return p
                mp.poderes = nova
                _, real, so, _, comum = mp.medir(time, n, c)
                mp.poderes = velha
                linha.append(so.get(NOME, 0.))
                todos.append(real)
                reais.setdefault(forma, {}).setdefault(n, []).append(real)
            print(f"{n:5} {c[0]:4} {c[1]:5} | {linha[0]:5.1f} {linha[1]:6.1f} {linha[2]:6.1f} {comum:8.1f}        | {todos[0]:5.1f} {todos[1]:6.1f} {todos[2]:6.1f}")
            if c == (1, 2):
                cancoes |= {(n, nome, tuple(v[k] for k in e.CANCAO)) for nome, v in time["Rafael"]["cancoes"].items()}
    if not cancoes:
        print("o kit dele não recebe canção de bardo que a conta veja")
    for n, nome, d in sorted(cancoes):
        print(f"canção do jogo, nível {n}: {nome} {d}")
    ruim = False
    for forma, r in reais.items():
        fortes = mp.fortes(r)
        ruim |= bool(fortes) and forma != "hoje"
        print(f"lei do equilíbrio, {forma}: níveis acima {fortes or 'nenhum'}")
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
