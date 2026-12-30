#!/usr/bin/env python3
"""sondar_familiar_na_vaga.py - familiar chamado AGORA, sem gravar depois, e um dos seis sai da equipe: o familiar toma a vaga? (parise-linux, 30/12/2026)

Numa COPIA _prova-*, com 6 na equipe e nenhum convidado: o heroi lanca Encontrar Familiar, o UVT0 sai por roteiro (LeaveParty) e so entao se grava. E a parte do convidados_item.patch que faltava ver.
Uso: ~/.cache/eet-vaga.sh python3 sondar_familiar_na_vaga.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--biblioteca ARQ.so] [--so-comparar]      ~1 min
     --biblioteca: outra versao dela, no lugar da da EET
Saida 0 = ficam cinco, e o familiar continua fora, como familiar; 1 = ele entrou na equipe, sumiu, ou a equipe mudou; 2 = sem prova
"""
import argparse
import os
import sys
from pathlib import Path

F = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(F))


def fases(ev, olha):
    """[(ms de folga DEPOIS, Lua)]"""
    salva = ev("SaveGame(1)")
    return [(6000, salva + " " + ev('SetGlobal("TUTFAM01","GLOBAL",1)')), (6000, ev('ActionOverride(Player1,ReallyForceSpellRES("SPWI123",Player1))')), (500, "uvLog('chamou.')"),
            (14000, ev('ActionOverride("UVT0",LeaveParty())')), (6000, olha + salva), (1000, "uvLog('fim')")]


def julgar(antes, depois):
    """(linhas, saida) de dois saves lidos pelo provar_familiar.ler"""
    fam = lambda s, onde: [n for n in s[onde] if n.lower().startswith("fam")]  # noqa: E731
    if len(antes["equipe"]) != 6 or fam(antes, "fora"):
        return [f"SEM PROVA: o comeco devia ter 6 na equipe e nenhum familiar: {sorted(antes['equipe'])} {fam(antes, 'fora')}"], 2
    if not fam(depois, "fora") and not fam(depois, "equipe"):
        return ["SEM PROVA: o familiar nao veio"], 2
    if "UVT0" in depois["equipe"]:
        return ["SEM PROVA: o UVT0 nao saiu"], 2
    ruim = []
    if set(depois["equipe"]) != set(antes["equipe"]) - {"UVT0"}:
        ruim.append(f"a equipe ficou {sorted(depois['equipe'])}")
    if not any(depois["fora"][n]["ea"] == 3 for n in fam(depois, "fora")):
        ruim.append("o familiar nao esta mais como familiar")
    return ruim or [f"certo: cinco na equipe e {fam(depois, 'fora')[0]} continua familiar"], int(bool(ruim))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--biblioteca", type=lambda x: Path(x).resolve(strict=True))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    import convidados
    import provar_familiar as p
    import provar_reforma as r
    import provar_volta as v
    if not a.so_comparar:
        if not convidados.serve(a.copia):
            print("SEM PROVA: a biblioteca nao conhece o executavel desta copia")
            return 2
        os.environ["UVABRIU_SO"] = str(a.biblioteca or convidados.compilar())
        fs = fases(r.eval_, p.OLHA)
        fase = lambda i: f"log:UVREF.fase.{i}[.] "  # noqa: E731
        passos = (v.ABRE + fase(1) + "saves:antes,1 " + "log:UVREF.chamou[.] foto:chamou " + fase(5) * 2 + "espera:3 saves:depois,2 foto:depois").split()
        p.jogar(a, r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fs) + "}\n", passos, 5)
    s = [v.ultimo(a.destino / "partida" / n) for n in ("antes", "depois")]
    if not all(s):
        print("SEM PROVA: falta um dos saves")
        return 2
    linhas, saida = julgar(*map(p.ler, s))
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
