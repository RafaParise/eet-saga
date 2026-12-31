#!/usr/bin/env python3
"""medir_poderes_dos_seis.py - P341, P370 e P378: quanto a equipe dos seis ganha com os 18 poderes do componente 2740? (so le)

A conta e a do equipe_de_seis.py: forca = raiz de (dano por rodada x vida que aguenta), com os seis nas classes deles, em quatro dias (1 ou 3 inimigos juntos, 2 ou 6 lutas). Dois numeros:
  teto   todos os poderes que rendem alguma coisa, cada um no melhor alvo, sem gastar a rodada de ninguem: mais que isso nao da
  real   quem lanca perde o golpe ou a magia daquela rodada; so entra o que ainda assim melhora a equipe
Dia mais duro possivel: os inimigos do dia gastam a vida inteira da equipe em `vez` rodadas; por isso uma rodada sem apanhar vale 1/vez.
FORA da conta, porque so valem contra um tipo de inimigo (e o livro nao da numero a isso): imunidade a silencio, medo, dreno, planta e sono, ver invisivel, +10 em armadilhas.
  comum  a regua: UMA magia Ordem (Command, 1o circulo, 1 rodada fora de combate) a mais por dia, na mesma conta
Dois limites: o do texto aprovado (2%) e o da lei do equilibrio, que e o do equipe_de_seis.py (forte demais = mais de 5% em TODOS os quatro dias de um nivel).
Uso: python3 ferramentas/medir_poderes_dos_seis.py JOGO [--niveis 1,2,3,5,10,20,30] [--teto 2]      saida 0 = dentro dos dois; 1 = passa de algum (diz qual e onde)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_de_seis as e  # noqa: E402
import medir_classes as mc  # noqa: E402

SEIS = {"BLADE": "Rafael", "TOTEMIC_DRUID": "Elowen", "SHADOWDANCER": "Valkyrja", "HELM": "Astrid", "SORCERER": "Kaira", "BERSERKER": "Bodil"}
FALHA = .5  # o inimigo da altura falha em metade das jogadas de salvamento
NO_TRES = "Cancao de Ilivarra", "Espirito que Cura", "Elo do Guardiao"  # so a partir do nivel 3
NADA = {"vida": 0., "dano": 0., "poupa": 0.}  # vida efetiva por luta, dano por rodada, parte do dano do dia que nao chega


def cura(m, pontos, lutas):
    """pontos de vida de verdade, uma vez por dia, em vida que aguenta por luta"""
    return pontos / (.75 * m["leva_g"] + .25 * m["leva_m"]) / lutas


def poderes(time, nivel, cenario):
    """{nome: (quem gasta a rodada ou None, ganho)}, cada um no aliado em que rende mais"""
    juntos, lutas = cenario
    vez = lutas * e.RODADAS
    alvo = lambda f: max(f(m) for m in time.values())  # noqa: E731

    def protege(m, ca=0, prot=0, parte=1.):
        golpe = m["leva_g"] * mc.acerto(m["inimigo"], m["ca"] - ca) / mc.acerto(m["inimigo"], m["ca"])
        antes, depois = .75 * m["leva_g"] + .25 * m["leva_m"], .75 * golpe + .25 * max(m["leva_m"] - prot / 40, 0)
        return m["vida"] * (antes / depois - 1) * parte

    p = {"Luz de Prata": ("Rafael", {"dano": alvo(lambda m: .2 * m["dano"]) / vez}),  # 2 decimos de rodada mais cedo, uma vez
         "Cancao de Ilivarra": ("Rafael", {"vida": alvo(lambda m: cura(m, 25, lutas))}),
         "Espirito que Cura": ("Elowen", {"vida": alvo(lambda m: cura(m, 17.5, lutas))}),
         "Entrar na Pedra": ("Valkyrja", {"vida": time["Valkyrja"]["vida"] * 3 / vez, "dano": -3 * time["Valkyrja"]["dano"] / vez}),
         "Elo do Guardiao": ("Astrid", {"vida": alvo(lambda m: protege(m, 1, 1, 1 / lutas))}),
         "Voz na Mente": ("Kaira", {"vida": alvo(lambda m: protege(m, 0, 5, 3 / vez))}),
         "A Taca que Nao Seca": (None, {"vida": protege(time["Kaira"], 0, 1 / 5)}),
         "Sussurro sem Boca": ("Kaira", {"dano": 10.5 * e.METADE / vez, "poupa": FALHA * 2 / vez / juntos}),
         "Dor que Sustenta": ("Bodil", {"vida": cura(time["Bodil"], 5.5 + nivel // 2, lutas)}),
         "Levanta ou Morre": (None, {"poupa": 1 / vez / 6, "dano": time["Bodil"]["dano"] / vez}),  # uma rodada a mais de pe, com a parte dela dos golpes
         "Desafio da Tribo": ("Bodil", {"poupa": .75 * FALHA * 3 / vez / juntos * alvo(lambda m: 1 - mc.acerto(m["inimigo"] + 5, m["ca"]) / mc.acerto(m["inimigo"], m["ca"]))})}
    return {n: (q, {**NADA, **g}) for n, (q, g) in p.items() if nivel > 2 or n not in NO_TRES}


def com(time, vez, ganhos, paga):
    d = sum(m["dano"] for m in time.values()) + sum(g["dano"] - (time[q]["dano"] / vez if paga and q else 0) for q, g in ganhos)
    v = (sum(m["vida"] for m in time.values()) + sum(g["vida"] for _, g in ganhos)) / (1 - sum(g["poupa"] for _, g in ganhos))
    return (d * v) ** .5


def medir(time, nivel, cenario):
    """(teto %, real %, {poder: ganho real sozinho em %}, os que valem a rodada, uma magia comum a mais em %)"""
    vez, p = cenario[1] * e.RODADAS, poderes(time, nivel, cenario)
    base = com(time, vez, [], False)
    pct = lambda ganhos, paga: 100 * (com(time, vez, ganhos, paga) / base - 1)  # noqa: E731
    so = {n: pct([x], True) for n, x in p.items()}
    bons = [n for n in p if so[n] > 0]
    comum = pct([("Astrid", {**NADA, "poupa": 1 / vez / cenario[0]})], True)
    return pct([x for x in p.values() if pct([x], False) > 0], False), pct([p[n] for n in bons], True), so, bons, comum


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--niveis", default="1,2,3,5,10,20,30")
    ap.add_argument("--teto", type=float, default=2)
    o = ap.parse_args(argv)
    j = e.abrir_jogo(o.jogo)
    quem = {SEIS[q[0]]: q for q in j.classes() if q[0] in SEIS}
    if len(quem) != 6:
        print("faltam classes no jogo:", set(SEIS.values()) - set(quem))
        return 2
    reais = {}
    for n in map(int, o.niveis.split(",")):
        for c in e.CENARIOS:
            time = {q: e.medir(j, k, n, c) for q, k in quem.items()}
            teto, real, so, bons, comum = medir(time, n, c)
            reais.setdefault(n, []).append(real)
            print(f"nivel {n:2}, {c[0]} inimigo(s), {c[1]} lutas: teto {teto:5.1f}%  real {real:5.1f}%  comum {comum:4.1f}%  " + ", ".join(f"{b} {so[b]:.1f}" for b in sorted(bons, key=lambda b: -so[b])))
    acima, lei = [n for n, r in reais.items() if max(r) > o.teto], fortes(reais)
    print(f"acima de {o.teto:g}% em algum dia: niveis {acima or 'nenhum'}")
    print(f"lei do equilibrio, mais de {100 * (1 - e.FOLGA):.0f}% em todos os dias: niveis {lei or 'nenhum'}")
    return int(bool(acima or lei))


def fortes(reais):
    """niveis em que o ganho passa da folga da lei em todos os dias"""
    return [n for n, r in reais.items() if min(r) > 100 * (1 - e.FOLGA)]


if __name__ == "__main__":
    sys.exit(main())
