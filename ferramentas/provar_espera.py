#!/usr/bin/env python3
"""provar_espera.py - P35, numa COPIA com o componente 620: o Kivan perde a paciencia, vai embora, e esta esperando no Braco Amigo para voltar.

Recruta o Kivan, faz vencer o prazo dele com os bandidos, deixa ele se despedir pela conversa do jogo, salva, vai ao Braco Amigo (BG2301), fala com ele
la e o chama de volta. Confere nos saves onde ele esta em cada parada e a ficha dele.
Uso: python3 ferramentas/provar_espera.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~1,5 min)
Saida 0 = foi, esperou e voltou igual; 1 = nao; 2 = a partida nao acabou.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402
import provar_convite as conv  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

LUGAR = "BG2301"
PARADAS = ("antes", "saiu", "voltou")


def fases():
    ev = r.eval_
    salva = p.OLHA + ev("SaveGame(1)")
    fala = ev('ActionOverride("Kivan",StartDialogNoSet(Player1))')
    return [(4000, "C:CreateCreature('kivan6') " + ev('ActionOverride("Kivan",JoinParty())')), (6000, salva),
            (9000, ev('SetGlobal("FindBandits","GLOBAL",1)') + " " + ev('SetGlobalTimer("Kivan","GLOBAL",1)')), (15000, fala),
            (6000, salva), (9000, f"game:SelectAll() uvC:MoveToArea('{LUGAR}')"), (14000, fala), (6000, salva), (1000, "uvLog('fim')")]


def lua():
    acha = "uvAcha = {'continuar nossa jornada'}"
    fala = re.sub(r"uvAcha = \{.*?\}", lambda _: acha, conv.FALA, count=1)
    return r.MOTOR + fala + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    return (v.ABRE + "log:UVREF.fase.2[.] espera:3 saves:antes,0 log:UVREF.fase.4[.] espera:4 foto:despedida log:UVREF.fase.5[.] espera:3 saves:saiu,0 "
            "log:UVREF.fase.6[.] espera:5 foto:estalagem log:UVREF.fase.7[.] log:UVREF.fase.8[.] espera:3 foto:voltou saves:voltou,0 log:UVREF.fim").split()


def onde(save):
    """(esta na equipe?, area, ficha) do Kivan"""
    g = v.gam_de(save).read_bytes()
    for ini, dentro in ((0x20, True), (0x30, False)):
        o, n = struct.unpack_from("<II", g, ini)
        for i in range(n):
            b = g[o + 352 * i:o + 352 * (i + 1)]
            co, ct = struct.unpack_from("<II", b, 4)
            cre = g[co:co + ct]
            if c.txt(cre[0x280:0x2A0]).lower() == "kivan":
                x = c.ler_cre(cre)
                if dentro or x["niveis"] and c.txt(b[0x18:0x20]):
                    yield dentro, c.txt(b[0x18:0x20]).upper(), x


def comparar(k):
    """k = {parada: [(dentro, area, ficha)]}"""
    ruim = []
    if not any(d for d, _, _ in k["antes"]):
        ruim.append("o Kivan nem entrou na equipe")
    if any(d for d, _, _ in k["saiu"]):
        ruim.append("ele nao foi embora: a prova nao vale")
    elif not any(a == LUGAR for _, a, _ in k["saiu"]):
        ruim.append(f"foi embora e nao espera em {LUGAR}: esta em {sorted({a for _, a, _ in k['saiu']})}")
    if not any(d for d, _, _ in k["voltou"]):
        ruim.append("nao voltou a equipe")
    elif not ruim:
        a, d = (next(x for dentro, _, x in k[q] if dentro) for q in ("antes", "voltou"))
        ruim += c.diferencas(c.sem_terreno(a), c.sem_terreno(d))
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        p.jogar(a, lua(), passos(), 1)
    k = {}
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        k[nome] = list(onde(s))
        print(nome, "equipe em", pas.ler(s)["area"], "| Kivan:", [("na equipe" if d else "fora", x) for d, x, _ in k[nome]])
    ruim = comparar(k)
    print(*ruim or ["o Kivan se despediu, esperou no Braco Amigo e voltou com a ficha igual"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
