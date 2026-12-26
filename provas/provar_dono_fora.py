#!/usr/bin/env python3
"""provar_dono_fora.py - o familiar de quem sai da equipe, numa CÓPIA (P229, P236; univo-core, 26/12/2026)

No BG2 (AR0700) a Aerie entra na vaga do 6º, chama o familiar, é dispensada, a equipe viaja sem ela, e ela volta. Em cada parada: onde está o familiar e quanta vida
a Aerie tem. O pedido: dispensada, o familiar fica com ELA e a vida extra também; na volta, os dois voltam juntos. Depois a equipe viaja com os dois; e por fim o
jogo passa ao Trono (Chapter 20) com o familiar ainda na idade velha, como fica quem voltou à equipe em outro jogo: ele tem de mudar de forma, com a vida extra de lá.
Uso: python3 provar_dono_fora.py COPIA DESTINO [--base SAVE_DO_BG2] [--consertado] [--so-comparar]     ~5 min
     --consertado: joga com consertos_familiar_idade.tph e consertos_familiar_fora.tph postos só durante a prova
Saída 0 = como no pedido; 1 = algo diferente; 2 = sem prova
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_trono as t

pp = t.pp
DONA, LONGE = "AERIE", "AR0800"
PARADAS = ("antes", "junto", "saiu", "longe", "voltou", "seguiu", "idade")
SALVA_EM = (3, 5, 7, 9, 12, 14, 16)
CONSERTOS = (t.IDADE, (("baldur.bcs", "baldur25.bcs", "bdbaldur.bcs"), "consertos_familiar_fora.tph"))
FAMILIAR = 3  # EA.IDS


def fases():
    ev, salva = pp.r.eval_, pp.r.eval_("SaveGame(1)")

    def ela(*acoes):
        return " ".join(ev(f'ActionOverride("{DONA}",{x})') for x in acoes)
    return [(8000, ev('SetGlobal("TUTFAM01","GLOBAL",1)') + " " + ev("ActionOverride(Player6,LeaveParty())") + " " + ev(f'MoveGlobal("AR0700","{DONA}",[912.660])')),
            (8000, ela("ClearActions(Myself)", "SetNumTimesTalkedTo(1)", "JoinParty()")), (7000, salva),
            (7000, ela(f'ReallyForceSpellRES("SPWI123","{DONA}")')), (7000, salva),
            (12000, ela("LeaveParty()")), (7000, salva),
            (20000, f"game:SelectAll() uvC:MoveToArea('{LONGE}')"), (7000, salva),
            (9000, ev(f'MoveGlobalObject("{DONA}",Player1)')), (9000, ela("ClearActions(Myself)", "JoinParty()")), (7000, salva),
            (20000, "game:SelectAll() uvC:MoveToArea('AR0700')"), (7000, salva),
            (25000, ev('SetGlobal("Chapter","GLOBAL",20)')), (7000, salva), (2000, "uvLog('fim')")]


def passos():
    r = pp.v.ABRE
    for i, (n, parada) in enumerate(zip(SALVA_EM, PARADAS), 1):  # copia na fase seguinte, com o save pronto; o jogo guarda 4 saves rápidos: pedir mais atrasava a cópia em 30 s
        r += f"log:UVREF.faz.{n}[.] foto:{parada} log:UVREF.faz.{n + 1}[.] saves:{parada},{min(i, 4)} "
    return r.split()


def ler(save):
    """{área da equipe, na equipe?, vida da dona, área dela, familiar: (área, nível), forma: 1 a 24, ea, vezes: quantas vezes o familiar está gravado}"""
    g = pp.v.gam_de(save).read_bytes()
    x = {"equipe": "", "dentro": False, "vida": None, "dona": None, "bicho": None, "forma": 0, "ea": 0, "vezes": 0}
    for onde, desloc in ((True, 0x20), (False, 0x30)):
        o, n = struct.unpack_from("<II", g, desloc)
        for p in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, p + 4)
            b, area = g[co:co + ct], pp.c.txt(g[p + 0x18:p + 0x20]).upper()
            nome = pp.c.txt(b[0x280:0x2A0]).upper()
            if onde and struct.unpack_from("<H", g, p + 2)[0] == 0:
                x["equipe"] = area
            if nome == DONA:
                x |= {"dentro": onde, "vida": struct.unpack_from("<H", b, 0x26)[0], "dona": area}
            if nome.startswith("UVFAM"):
                x |= {"bicho": (area, b[0x234]), "forma": int(pp.c.txt(b[0x2CC:0x2D4])[4:6] or 0), "ea": b[0x270], "vezes": x["vezes"] + 1}
    return x


def comparar(s):
    ruim, extra = [], (s["junto"]["vida"] or 0) - (s["antes"]["vida"] or 0)
    if not s["antes"]["dentro"] or not s["junto"]["bicho"] or extra <= 0:
        return [f"SEM PROVA: a dona não entrou ou o familiar não nasceu: {s['antes']} / {s['junto']}"]
    for n in ("saiu", "longe"):
        if s[n]["dentro"]:
            return [f"SEM PROVA: em '{n}' ela ainda está na equipe"]
    if s["longe"]["equipe"] != LONGE:
        return [f"SEM PROVA: a equipe não viajou: {s['longe']['equipe']}"]
    for n in ("saiu", "longe", "voltou"):
        if s[n]["vida"] != s["junto"]["vida"]:
            ruim.append(f"{n}: a vida dela era {s['junto']['vida']} e está em {s[n]['vida']}")
        if not s[n]["bicho"] or s[n]["bicho"][0] != s[n]["dona"]:
            ruim.append(f"{n}: ela está em {s[n]['dona']!r} e o familiar em {s[n]['bicho'] and s[n]['bicho'][0]!r}")
    ruim += [f"{n}: o familiar está gravado {x['vezes']} vezes" for n, x in s.items() if x["bicho"] and x["vezes"] != 1]
    if not s["voltou"]["dentro"]:
        ruim.append("voltou: ela não entrou de novo na equipe")
    for n in ("voltou", "seguiu", "idade"):
        if s[n]["ea"] != FAMILIAR:
            ruim.append(f"{n}: a criatura não está como familiar (ea {s[n]['ea']})")
    if not s["seguiu"]["bicho"] or not s["seguiu"]["bicho"][0] == s["seguiu"]["dona"] == s["seguiu"]["equipe"] != LONGE:
        ruim.append(f"seguiu: a equipe está em {s['seguiu']['equipe']!r}, ela em {s['seguiu']['dona']!r} e o familiar em {s['seguiu']['bicho']}")
    if s["idade"]["forma"] != s["voltou"]["forma"] + 8:
        ruim.append(f"idade: a forma era {s['voltou']['forma']} e está em {s['idade']['forma']}")
    if s["idade"]["vida"] != s["voltou"]["vida"] + 12:
        ruim.append(f"idade: a vida dela era {s['voltou']['vida']} e está em {s['idade']['vida']}; no Trono são 12 a mais")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--consertado", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.consertos = CONSERTOS
    if not a.so_comparar and t.jogar(a, t.moldura(fases()), passos()):
        return 2
    lidas = {}
    for n in PARADAS:
        s = pp.v.ultimo(a.destino / "partida" / n)
        if not s:
            print(f"SEM PROVA: a partida não chegou a {n}")
            return 2
        lidas[n] = ler(s)
        print(n, lidas[n])
    ruim = comparar(lidas)
    print(*ruim or ["o familiar e a vida extra ficam com a dona, fora e na volta"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
