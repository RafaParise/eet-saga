#!/usr/bin/env python3
"""medir_experiencia_baixa.py - P292, numa COPIA: o que o jogo faz com o NIVEL quando a experiencia de alguem baixa, e quando volta a subir.

Tres pessoas, tres jeitos: a acao AddXPObject com numero negativo, o efeito 104 somando negativo e o efeito 104 fixando um valor menor. Depois um descanso, e depois
experiencia que ainda nao chega ao proximo nivel. Compara nivel, vida maxima e TAC0 no save. Serve a "Apagar a viagem" (docs/FALAS-LUTH.md, secao 12).
Uso: python3 medir_experiencia_baixa.py COPIA_DO_JOGO DESTINO [--so-comparar]   (~2 min)
Saida 0 = os tres jeitos medidos; 2 = sem prova
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import medir_regras_vida as mv

des, p, r, v = mv.des, mv.p, mv.r, mv.v
TIRA, FIXA, DEVOLVE = 150000, 60000, 60000
JEITOS = {4: ("UVT3", "acao AddXPObject negativa"), 5: ("UVT4", "efeito 104 somando negativo"), 2: ("UVT1", "efeito 104 fixando menos")}  # vaga: quem, como
PARADAS = ("antes", "baixou", "dormiu", "subiu")


def magias():
    return {"UVRMENOS": des.magia(104, -TIRA, 0), "UVRFIXA": des.magia(104, FIXA, 1)}


def fases():
    ev = r.eval_
    salva = (12000, ev("SaveGame(1)"))

    def em(quem, acao):
        return ev(f'ActionOverride("{quem}",{acao})')
    tira = " ".join((em("UVT3", f'AddXPObject("UVT3",-{TIRA})'), em("UVT4", 'ApplySpellRES("UVRMENOS",Myself)'), em("UVT1", 'ApplySpellRES("UVRFIXA",Myself)')))
    return [(3000, "uvLog('comeca')"), salva, (5000, tira), salva, (9000, ev("RestParty()")), salva, (5000, " ".join(em(q, f'AddXPObject("{q}",{DEVOLVE})') for q, _ in JEITOS.values())), salva,
            (1000, "uvLog('fim')")]


def lua():
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    onde = [i for i, (_, x) in enumerate(fases(), 1) if "SaveGame" in x]
    return (v.ABRE + " ".join(f"pula:UVREF.fase.{i}[.] espera:3 saves:{nome},1" for nome, i in zip(PARADAS, onde)) + " foto:fim").split()


def ler(save):
    """{vaga: (experiencia, nivel, vida maxima, TAC0)}"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    s = {}
    for e in range(o, o + 352 * n, 352):
        c, = struct.unpack_from("<I", g, e + 4)
        s[struct.unpack_from("<H", g, e + 2)[0]] = (struct.unpack_from("<I", g, c + 0x18)[0], g[c + 0x234], struct.unpack_from("<h", g, c + 0x26)[0], struct.unpack_from("<b", g, c + 0x52)[0])
    return s


def comparar(s):
    """[(jeito, frase)] por pessoa; None no lugar da frase = a experiencia nem mudou, o jeito nao serve"""
    out = []
    for vaga, (_, jeito) in JEITOS.items():
        a, b, c, z = (s[q][vaga] for q in PARADAS)
        if b[0] >= a[0]:
            out.append((jeito, None))
            continue
        caiu = [nome for nome, i in (("nivel", 1), ("vida maxima", 2), ("TAC0", 3)) if b[i] != a[i]]
        frase = f"experiencia {a[0]} -> {b[0]}; " + (f"mudou {', '.join(caiu)}: {a[1:]} -> {b[1:]}" if caiu else f"nivel, vida e TAC0 ficam: {a[1:]}")
        out.append((jeito, f"{frase}; depois de dormir {c}; com {DEVOLVE} de volta {z}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar and not mv.jogar(a, magias(), lua(), passos()):
        return 2
    print(*re.findall(r"UVREF ERRO.*", (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace")), sep="\n")
    saves = [v.ultimo(a.destino / "partida" / q) for q in PARADAS]
    if not all(saves):
        print("SEM PROVA: a partida nao gravou as quatro paradas")
        return 2
    linhas = comparar({q: ler(x) for q, x in zip(PARADAS, saves)})
    for jeito, frase in linhas:
        print(jeito, "|", frase or "SEM EFEITO: a experiencia nao baixou")
    return 0 if any(f for _, f in linhas) else 2


if __name__ == "__main__":
    sys.exit(main())
