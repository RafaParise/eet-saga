#!/usr/bin/env python3
"""provar_familiares_juntos.py - varios da equipe lancam Encontrar Familiar no MESMO instante, numa COPIA (P34; pc-linux, 31/12/2026)

Num save do BG2, os cinco que nao sao o protagonista lancam juntos (--todos: ele tambem). Cada um tem de ficar com a sua vaga, e cada vaga com um familiar vivo e gravado uma vez.
Uso: python3 provar_familiares_juntos.py COPIA DESTINO [--base SAVE_DO_BG2] [--todos | --morre | --duas] [--consertado] [--so-comparar]     ~1 min
     --morre: tres dos cinco morrem com o feitico no ar (logo depois, um e tres instantes depois); --duas: a segunda pessoa lanca duas vezes seguidas. Nenhuma vaga pode sobrar ocupada.
     --consertado: joga com o consertos_familiar_vaga.tph posto so durante a prova
Saida 0 = um familiar para cada um; 1 = faltou ou dobrou; 2 = sem prova
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_trono as t  # antes do outro: a EET tem um arquivo com este nome, e o provar_ida_ao_vale poe a pasta dela na frente  # isort: skip
import provar_ida_ao_vale as ida  # isort: skip

pp = t.pp
CONSERTOS = ((("k#famsum.bcs",), "consertos_familiar_vaga.tph"),)
SALVA_EM = (3, 5)
PARADAS = ("antes", "depois")


MORREM = {3: "", 4: "SmallWait(1)", 5: "SmallWait(3)"}  # quem morre com o feitico no ar, e quanto espera depois de lancar


def fases(todos=False, morre=False, duas=False):
    ev, salva = pp.r.eval_, pp.r.eval_("SaveGame(1)")
    depois = [a for p, espera in MORREM.items() for a in ([f"ActionOverride(Player{p},{espera})"] if espera else []) + [f"ActionOverride(Player{p},Kill(Myself))"]] if morre else []
    depois += ['ActionOverride(Player2,ReallyForceSpellRES("SPWI123",Player2))'] if duas else []
    lancam = " ".join(ev(f'ActionOverride(Player{p},ReallyForceSpellRES("SPWI123",Player{p}))') for p in range(1 if todos else 2, 7))
    lancam = " ".join([lancam, *map(ev, depois)])
    return [(6000, ev('SetGlobal("TUTFAM01","GLOBAL",1)')), (2000, "uvLog('pronto')"), (1000, salva), (7000, lancam), (9000, salva), (7000, "uvLog('salvou')"), (2000, "uvLog('fim')")]


def passos():
    r = pp.v.ABRE
    for i, (n, parada) in enumerate(zip(SALVA_EM, PARADAS), 1):
        r += f"log:UVREF.faz.{n}[.] foto:{parada} log:UVREF.faz.{n + 1}[.] saves:{parada},{i} "
    return r.split()


def ler(save):
    """{equipe: [(nome, vaga)] na ordem em que entraram; bichos: {uvfam<n>: vezes}; heroi: familiares do protagonista; ocupadas: as vagas com UVFOC<n> ligada; presos: donos com UVFDONO<n> ligada}"""
    g = pp.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x38)
    ligadas = {pp.c.txt(g[i:i + 32]).upper() for i in range(o, o + 84 * n, 84) if struct.unpack_from("<i", g, i + 0x28)[0] == 1}
    x = {"equipe": [], "bichos": {}, "heroi": 0, "ocupadas": [n for n in range(1, 9) if f"UVFOC{n}" in ligadas], "presos": [n for n in range(1, 6) if f"UVFDONO{n}" in ligadas]}
    for dentro, desloc in ((True, 0x20), (False, 0x30)):
        o, n = struct.unpack_from("<II", g, desloc)
        for p in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, p + 4)
            b = g[co:co + ct]
            nome = pp.c.txt(b[0x280:0x2A0]).lower()
            if dentro:
                x["equipe"].append((nome, ida.locais(b).get("UVFAM", 0)))
            elif nome.startswith("uvfam"):
                x["bichos"][nome] = x["bichos"].get(nome, 0) + 1
            elif nome.startswith("fam") and b[0x270] == 3:
                x["heroi"] += 1
    return x


def comparar(antes, depois, todos=False):
    if len(antes["equipe"]) != 6 or antes["bichos"] or any(v for _, v in antes["equipe"]) or (todos and antes["heroi"]):
        return [f"SEM PROVA: a equipe tinha de ter seis, sem familiar: {antes}"]
    if not any(v for _, v in depois["equipe"]) and depois["heroi"] == antes["heroi"]:
        return [f"SEM PROVA: ninguem chamou familiar: {depois}"]
    vagas = sorted(v for _, v in depois["equipe"][1:])
    ruim = [f"marca de feitico no ar presa nos donos {depois['presos']}"] if depois["presos"] else []
    ruim += [] if vagas == [1, 2, 3, 4, 5] else [f"as vagas dos cinco sao {vagas}, e tinham de ser uma para cada um"]
    ruim += [f"{b} esta gravado {depois['bichos'].get(b, 0)} vezes" for b in (f"uvfam{n}" for n in range(1, 6)) if depois["bichos"].get(b) != 1]
    if depois["equipe"][0][1]:
        ruim.append("o protagonista ocupou uma vaga dos outros")
    if todos and depois["heroi"] != antes["heroi"] + 1:
        ruim.append(f"o protagonista tem {depois['heroi']} familiar(es)")
    return ruim


def comparar_vagas(antes, depois, vivos):
    """com morte ou feitico repetido: vaga ocupada, dono e bicho sao os mesmos, uma vez cada, e todo vivo tem o seu"""
    if len(antes["equipe"]) != 6 or antes["bichos"] or antes["ocupadas"] or any(v for _, v in antes["equipe"]):
        return [f"SEM PROVA: a equipe tinha de ter seis, sem familiar: {antes}"]
    donos = sorted(v for _, v in depois["equipe"] if v)
    if not donos:
        return [f"SEM PROVA: ninguem chamou familiar: {depois}"]
    ruim = [f"a pessoa {p} esta viva e sem familiar" for p in vivos if not depois["equipe"][p - 1][1]]
    if depois["presos"]:
        ruim.append(f"marca de feitico no ar presa nos donos {depois['presos']}")
    if depois["ocupadas"] != donos:
        ruim.append(f"vagas ocupadas {depois['ocupadas']}, e as dos donos sao {donos}")
    if depois["bichos"] != {f"uvfam{n}": 1 for n in donos}:
        ruim.append(f"familiares {depois['bichos']}, e as vagas dos donos sao {donos}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=t.BASE)
    for x in ("--todos", "--morre", "--duas", "--consertado", "--so-comparar"):
        ap.add_argument(x, action="store_true")
    a = ap.parse_args(argv)
    if a.todos + a.morre + a.duas > 1:
        ap.error("--todos, --morre e --duas sao partidas diferentes")
    a.consertos = CONSERTOS
    if not a.so_comparar and t.jogar(a, t.moldura(fases(a.todos, a.morre, a.duas)), passos()):
        return 2
    lidas = {}
    for n in PARADAS:
        s = pp.v.ultimo(a.destino / "partida" / n)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {n}")
            return 2
        lidas[n] = ler(s)
        print(n, lidas[n])
    if a.morre or a.duas:
        ruim, certo = comparar_vagas(lidas["antes"], lidas["depois"], [p for p in range(2, 7) if not (a.morre and p in MORREM)]), "nenhuma vaga presa: cada vaga ocupada tem dono e familiar"
    else:
        ruim, certo = comparar(lidas["antes"], lidas["depois"], a.todos), "um familiar para cada um, lancados no mesmo instante"
    print(*ruim or [certo], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
