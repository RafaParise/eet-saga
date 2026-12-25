#!/usr/bin/env python3
"""provar_gatilhos_area.py - P169, numa COPIA: vai a cada area, liga as variaveis que o gatilho de historia espera e ve se ELE dispara (o roteiro e o do jogo, sem mudar nada)

Entram os gatilhos que `gatilhos_chefes.py` acha em roteiro de area e que so dependem de variavel e de morte (a morte entra pela variavel que o motor liga quando alguem morre, SPRITE_IS_DEAD).
Disparou = a variavel que a resposta do bloco muda ficou com o valor dela, ou a cena comecou (o jogo tira a barra lateral da tela).
Quem nao dispara na partida de varios e repetido SOZINHO: outro gatilho da mesma area pode ter levado a equipe embora.
Uso: python3 provar_gatilhos_area.py COPIA DESTINO [--so AR2300,ID1100] --plano    --plano: so le, diz o que da para disparar e o que nao da, com o motivo
Saida 0 = todos os que dao dispararam; 1 = algum nao disparou nem sozinho, ou condicao impossivel; 2 = sem prova
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatilhos_chefes as gc  # noqa: E402
import historia_intacta as h  # noqa: E402

LONGE = 2 ** 30
# (nome do gatilho) -> valores que o fazem verdadeiro e falso, dado o numero do roteiro
SERVE = {"global": lambda v, n: v == n, "globalgt": lambda v, n: v > n, "globallt": lambda v, n: v < n,
         "globaltimerexpired": lambda v, n: 0 < v < 100, "globaltimernotexpired": lambda v, n: v >= LONGE}


def valor(conds):
    """o valor que satisfaz todas as condicoes [(negada, gatilho, numero)] da mesma variavel; None = impossivel"""
    tenta = sorted({x for _, _, n in conds for x in (n - 1, n, n + 1)} | {0, 1, LONGE}, key=lambda x: (x < 0, abs(x)))
    return next((v for v in tenta if all(SERVE[g](v, n) != nao for nao, g, n in conds)), None)


def preparo(g, area):
    """({(variavel, escopo): valor}, motivo de nao dar)"""
    conds = collections.defaultdict(list)
    for x in g["vars"]:
        m = re.fullmatch(r"(!?)(\w+)\((.*),([^,]*),(-?\d+)\)", x)
        if not m or m[2] not in SERVE:
            return {}, f"compara de um jeito que variavel solta nao resolve: {x}"
        escopo = area.upper() if m[4].upper() == "MYAREA" else m[4].upper()
        if escopo not in ("GLOBAL", area.upper()):
            return {}, f"a variavel {m[3]} mora em {m[4]}, fora do alcance do console"
        conds[m[3].upper(), escopo].append((m[1] == "!", m[2], int(m[5])))
    for q in g["mortes"]:
        if q == gc.PROPRIO:
            return {}, "roteiro de criatura"
        conds[f"SPRITE_IS_DEAD{q.lstrip('!')}".upper(), "GLOBAL"].append((q.startswith("!"), "globalgt", 0))
    out = {k: valor(c) for k, c in conds.items()}
    ruim = [k[0] for k, v in out.items() if v is None]
    return (out, f"IMPOSSIVEL: as condicoes sobre {', '.join(ruim)} se contradizem") if ruim else (out, "")


def sinal(resp, prep, area):
    """(variavel, escopo, valor) que a resposta muda e que serve de prova; None = so a cena"""
    for _, acoes in resp:
        for x in acoes:
            m = re.match(r'30OB .*OB (-?\d+) .*?"([^"]*)"', x)
            if m and len(m[2]) > 6:
                k = m[2][6:].upper(), {"MYAREA": area.upper()}.get(m[2][:6].upper(), m[2][:6].upper())
                if k[1] in ("GLOBAL", area.upper()) and prep.get(k, 0) != int(m[1]):
                    return *k, int(m[1])
    return None


def planejar(l, gat, dono):
    """[{id, area, prep, sinal, motivo}] de cada gatilho de roteiro de area"""
    out, blocos = [], {}
    for g in gat:
        if g["roteiro"] not in dono:
            continue
        area = sorted(dono[g["roteiro"]])[0]
        prep, motivo = preparo(g, area)
        if g["outras"] and not motivo.startswith("IMPOSSIVEL"):
            motivo = "depende de " + ", ".join(sorted(set(g["outras"])))
        if g["roteiro"] not in blocos:
            blocos[g["roteiro"]] = h.bcs(l.ler(g["roteiro"], "bcs"))
        out.append({"id": f"{g['roteiro']}#{g['bloco']}", "area": area, "jogo": g["jogo"], "faz": g["faz"], "prep": prep, "motivo": motivo,
                    "sinal": sinal(blocos[g["roteiro"]][g["bloco"]][1], prep, area), "cena": any(n in gc.CENA for n, _ in g["faz"])})
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path, nargs="?")
    a.add_argument("--so", type=lambda s: s.lower().split(","))
    a.add_argument("--plano", action="store_true")
    a = a.parse_args(argv)
    l, gat, _, _, _, dono, _, usa = gc.levantar(a.copia)
    gc.dar_jogo(gat, dono, usa, {}, {})
    plano = [x for x in planejar(l, gat, dono) if not a.so or x["area"] in a.so]
    da = [x for x in plano if not x["motivo"]]
    print(f"{len(plano)} gatilhos em roteiro de area; {len(da)} da para disparar por variavel ({sum(bool(x['sinal']) for x in da)} com variavel de prova), em {len({x['area'] for x in da})} areas")
    for m, n in collections.Counter(re.sub(r":.*|a variavel \S+", "", x["motivo"]) for x in plano if x["motivo"]).most_common():
        print(f"  {n:3} {m.strip()}")
    for x in plano:
        if x["motivo"].startswith("IMPOSSIVEL"):
            print("  ", x["id"], x["motivo"], x["faz"])
    if a.plano:
        return 0
    print("SEM PROVA: o disparo em jogo ainda nao foi escrito; por enquanto so --plano")
    return 2


if __name__ == "__main__":
    sys.exit(main())
