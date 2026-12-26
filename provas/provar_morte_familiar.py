#!/usr/bin/env python3
"""provar_morte_familiar.py - familiar que morre na MESMA área em que foi chamado: o dono paga e pode chamar outro? numa CÓPIA (P34; univo-core, 26/12/2026)

O 770 reconhece a morte por Dead("uvfam<n>"), pelo nome; e o recém-chamado fica sem nome até a equipe trocar de área (visto na conversa da mochila). A segunda pessoa chama o dela no BG2,
ele morre ali mesmo, e ela chama outro.
Uso: python3 provar_morte_familiar.py COPIA DESTINO [--base SAVE_DO_BG2] [--so-comparar]     ~2 min
Saída 0 = pagou 1 de Constituição e a vida extra, e o segundo nasceu; 1 = não; 2 = sem prova
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_conversa_familiar as conversa
import provar_trono as t

pp = t.pp
ev = pp.r.eval_
PARADAS, SALVA_EM = ("antes", "tem", "morreu", "outro"), (3, 5, 7, 9)


def fases():
    chama, salva = ev('ActionOverride(Player2,ReallyForceSpellRES("SPWI123",Player2))'), ev("SaveGame(1)")
    return [(1000, ev('SetGlobal("TUTFAM01","GLOBAL",1)')), (6000, salva), (8000, chama), (6000, salva), (15000, ev('Kill("uvfam1")')), (6000, salva), (9000, chama), (6000, salva), (2000, "uvLog('fim')")]


def passos():
    r = pp.v.ABRE
    for i, (n, nome) in enumerate(zip(SALVA_EM, PARADAS), 1):
        r += f"log:UVREF.faz.{n}[.] " * 2 + f"foto:{nome} saves:{nome},{i} "
    return r.split()


def ler(save):
    """{con, vida máxima da segunda pessoa, vivo: há familiar dela com vida e área}"""
    g = pp.v.gam_de(save).read_bytes()
    x = {"con": 0, "vida": 0, "vivo": False}
    for onde, desloc in ((True, 0x20), (False, 0x30)):
        o, n = struct.unpack_from("<II", g, desloc)
        for p in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, p + 4)
            c = g[co:co + ct]
            if onde and struct.unpack_from("<H", g, p + 2)[0] == 1:
                x |= {"con": c[0x23D], "vida": struct.unpack_from("<H", c, 0x26)[0]}
            if pp.c.txt(c[0x280:0x2A0]).lower().startswith("uvfam") and pp.c.txt(g[p + 0x18:p + 0x20]) and not struct.unpack_from("<I", c, 0x20)[0] & 0x800 and struct.unpack_from("<H", c, 0x24)[0]:
                x["vivo"] = True
    return x


def comparar(s):
    extra = s["tem"]["vida"] - s["antes"]["vida"]
    if not s["tem"]["vivo"] or extra <= 0:
        return [f"SEM PROVA: o familiar não nasceu: {s['tem']}"]
    if s["morreu"]["vivo"]:
        return ["SEM PROVA: o familiar não morreu"]
    ruim = []
    if s["morreu"]["con"] != s["antes"]["con"] - 1:
        ruim.append(f"o dono não pagou a Constituição: era {s['antes']['con']} e está em {s['morreu']['con']}")
    if s["morreu"]["vida"] >= s["tem"]["vida"]:
        ruim.append(f"a vida extra ficou: {s['tem']['vida']} com ele, {s['morreu']['vida']} depois da morte")
    return ruim + ([] if s["outro"]["vivo"] else ["a magia não chama outro: o dono ficou sem familiar para sempre"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.consertado, s = False, {}
    if not a.so_comparar and t.jogar(a, t.moldura(fases()) + conversa.FALA, passos()):
        return 2
    for nome in PARADAS:
        save = pp.v.ultimo(a.destino / "partida" / nome)
        if not save:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        s[nome] = ler(save)
        print(nome, s[nome])
    ruim = comparar(s)
    print(*ruim or ["morreu na área em que nasceu: o dono pagou e chamou outro"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
