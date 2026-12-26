#!/usr/bin/env python3
"""provar_resgate_familiar.py - familiar que ficou para trás numa cena volta para o dono, numa CÓPIA (P82, P229; univo-core, 26/12/2026)

No BG2 (AR0700) o protagonista e a segunda pessoa chamam cada um o seu. A equipe é levada para outra área (AR0800) pessoa por pessoa, com LeaveAreaLUA, como fazem as cenas. Meio minuto
depois têm de estar com os donos, uma vez só no save. A equipe viaja: eles vão junto. Por fim o da segunda pessoa é guardado na mochila, onde ele continua existindo sem área: o resgate NÃO
pode puxá-lo para o chão.
Uso: python3 provar_resgate_familiar.py COPIA DESTINO [--base SAVE_DO_BG2] [--consertado] [--so-comparar]     ~3 min
Saída 0 = voltaram; 1 = ficaram para trás; 2 = sem prova. Sem --consertado, no jogo de hoje, o esperado é 1
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import provar_conversa_familiar as conversa
import provar_trono as t

pp = t.pp
ev = pp.r.eval_
LONGE = "AR0800"
PARADAS, SALVA_EM = ("juntos", "longe", "depois", "viagem", "mochila"), (5, 7, 9, 11, 15)
CONSERTOS = ((("baldur.bcs", "baldur25.bcs", "bdbaldur.bcs"), "consertos_familiar_resgate.tph"),)
NOMES = re.compile(r"(uvfam\d|fam(psd|fair|fer|rab|cat|imp|dust|quas)25|fam(psd|fair|fer|rab|cat|imp|dust|quas))$", re.I)


def fases():
    salva = ev("SaveGame(1)")
    vai = " ".join(ev(f'ActionOverride(Player{i},LeaveAreaLUA("{LONGE}","",[{680 + 20 * i}.700],0))') for i in range(1, 7))  # o que as cenas fazem: cada pessoa é levada, e ninguém fala do familiar
    return [(1000, ev('SetGlobal("TUTFAM01","GLOBAL",1)')), (7000, ev('ActionOverride(Player2,ReallyForceSpellRES("SPWI123",Player2))')),
            (7000, ev('ActionOverride(Player1,ReallyForceSpellRES("SPWI123",Player1))')), (6000, salva), (5000, vai), (6000, salva), (24000, "uvLog('espera')"), (6000, salva),
            (20000, f"game:SelectAll() uvC:MoveToArea('AR1000')"), (6000, salva),
            (1500, ev('ActionOverride("uvfam1",ClearActions(Myself))') + " " + ev('ActionOverride("uvfam1",JumpToObject(Player2))')), (30000, ev('ActionOverride("uvfam1",Dialogue(Player2))')), (1000, "uvLog('guardado')"), (6000, salva), (2000, "uvLog('fim')")]


def passos():
    r = pp.v.ABRE
    for i, (n, nome) in enumerate(zip(SALVA_EM, PARADAS), 1):
        r += f"log:UVREF.faz.{n}[.] " * 2 + f"foto:{nome} saves:{nome},{i} "
    return r.split()


def ler(save):
    """(área da equipe, {familiar: [áreas em que está gravado]})"""
    g = pp.v.gam_de(save).read_bytes()
    equipe, bichos = "", {}
    for onde, desloc in ((True, 0x20), (False, 0x30)):
        o, n = struct.unpack_from("<II", g, desloc)
        for p in range(o, o + 352 * n, 352):
            co, _ = struct.unpack_from("<II", g, p + 4)
            nome, area = pp.c.txt(g[co + 0x280:co + 0x2A0]).lower(), pp.c.txt(g[p + 0x18:p + 0x20]).upper()
            if onde and struct.unpack_from("<H", g, p + 2)[0] == 0:
                equipe = area
            if NOMES.match(nome):
                bichos.setdefault(nome, []).append(area)
    return equipe, bichos


def comparar(s):
    todos = s["juntos"][1]
    if len(todos) != 2 or any(a != [s["juntos"][0]] for a in todos.values()):
        return [f"SEM PROVA: eram para ser dois familiares ao lado dos donos: {s['juntos']}"]
    if s["longe"][0] != LONGE:
        return [f"SEM PROVA: a equipe não foi levada a {LONGE}: {s['longe']}"]
    ruim = [f"mochila: {n} está em {a}, e devia estar sem área" for n, a in s["mochila"][1].items() if n == "uvfam1" and a != [""]]
    return ruim + [f"{p}: {n} está em {s[p][1].get(n)}, e a equipe em {s[p][0]}" for p in ("depois", "viagem") for n in todos if s[p][1].get(n) != [s[p][0]]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--consertado", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.consertos, s = CONSERTOS, {}
    if not a.so_comparar and t.jogar(a, t.moldura(fases()) + conversa.FALA, passos()):
        return 2
    for nome in PARADAS:
        save = pp.v.ultimo(a.destino / "partida" / nome)
        if not save:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        s[nome] = ler(save)
        print(nome, *s[nome])
    ruim = comparar(s)
    ficaram = [n for n, a in s["longe"][1].items() if a != [s["longe"][0]]]
    print("logo depois da cena, para trás:", *ficaram or ["ninguém: o motor leva o familiar sozinho"])
    print(*ruim or ["os dois voltam para o dono e seguem a viagem"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
