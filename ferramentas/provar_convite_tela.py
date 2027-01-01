#!/usr/bin/env python3
"""provar_convite_tela.py - P227, numa COPIA com o 1650: com 6 na equipe, o Minsc e a Dynaheir entram pelo JoinParty do jogo e o botao da tela "quem sai?" os leva como 7o e 8o.

Cobra: a equipe segue com as mesmas 6 pessoas; os dois ficam como convidados, na area dela; depois do 8o nao ha mais lugar; e, para os roteiros, os dois contam
como da equipe (InParty, IsValidForPartyDialogue; !InParty da falso), sem contar quem nao esta e sem mudar o numero de pessoas da equipe.
Uso: python3 ferramentas/provar_convite_tela.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~2 min)
Saida 0 = tudo isso; 1 = algo diferente; 2 = a partida nao acabou. As fotos se olham a mao.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402
import provar_dois_convidados as d  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

PARADAS = ("antes", "oito")
# global -> (condicao, tem de valer?). O roteiro e do Minsc convidado
CONDICOES = {
    "uvi1": ('InParty("MINSC")', True), "uvi2": ('InParty(Myself)', True), "uvi3": ('IsValidForPartyDialogue("DYNAHEIR")', True), "uvi4": ('InPartyAllowDead("DYNAHEIR")', True),
    "uvi5": ('NumInParty(6)', True), "uvi6": ('!InParty("DYNAHEIR")', False), "uvi7": ('InParty("XZAR")', False), "uvi8": ('!InParty("XZAR")', True)}
ROTEIRO = "".join(f'IF\n  Global("{g}","GLOBAL",0)\n  {c}\nTHEN\n  RESPONSE #100\n    SetGlobal("{g}","GLOBAL",1)\n    Continue()\nEND\n\n' for g, (c, _) in CONDICOES.items())

# com o roteiro automatico desligado a biblioteca cala o convidado, como o jogo faz com a equipe; o save da bateria vem com ele desligado (01/01/2027: as oito condicoes em branco)
LIGA = "uvLog('ia ' .. tostring(game:GetPartyAI())) if not game:GetPartyAI() then game:ToggleAI() end "


def fases():
    """[(ms de folga DEPOIS, so no mundo?, Lua)]"""
    ev = r.eval_
    cria = " ".join(f"C:CreateCreature('{f}') " + ev(f'ActionOverride("{q}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{q}",JumpToPoint([{1000 + 60 * i}.740]))')
                    for i, (q, f) in enumerate(d.DOIS.items()))
    def entra(q):
        return (9000, True, ev(f'ActionOverride("{q}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{q}",JoinParty())'))
    return [(6000, True, ev("SaveGame(1)")), (4000, True, cria), entra("MINSC"), (4000, True, "uvLog('lugar depois do 7o ' .. uvConvPode())"), entra("DYNAHEIR"),
            (5000, True, LIGA + "uvLog('lista ' .. uvConvDiag()) uvLog('quantos ' .. #uvConvidados()) " + ev('ActionOverride("MINSC",ChangeAIScript("uvcond",CLASS))')),
            (3000, True, "uvLog('lista ' .. uvConvDiag())"), (3000, True, "uvLog('lista ' .. uvConvDiag())"),
            (6000, True, p.OLHA + ev("SaveGame(1)")), (7000, True, "uvLog('salvou')"), (1000, True, "uvBarra('DYNAHEIR') uvLog('classes ' .. uvConvDiag())"),
            (5000, True, "C:CreateCreature('xzar6')"), (6000, True, ev('ActionOverride("XZAR",JoinParty())')), (1000, False, "uvLog('nono ' .. uvConvPode() .. ' espera ' .. game:GetCharacterOverflowCount()) uvLog('fim')")]


def lua():
    return r.MOTOR + d.BARRA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fases()) + "}\n"


def passos():
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "
    botao = "clique:WORLD_PICKPARTY/uvConvConvida "
    return (v.ABRE + fase(1) + "saves:antes,1 " + fase(3) + "espera:3 foto:setimo " + botao + "espera:2 foto:entrou7 " + fase(5) + "espera:3 foto:oitavo " + botao
            + "espera:2 foto:entrou8 " + fase(9) + "espera:3 foto:oito " + fase(10) + "saves:oito,2 clique:1173,484 espera:2 foto:barra " + fase(14) + "foto:nono").split()


def comparar(s, log):
    ruim = []

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)
    a, z = s["antes"], s["oito"]
    cobra(len(a["equipe"]) == 6 and set(z["equipe"]) == set(a["equipe"]), f"a equipe mudou: {sorted(a['equipe'])} -> {sorted(z['equipe'])}")
    for q in d.DOIS:
        y = next((y for n, y in z["fora"].items() if n.upper() == q), None)
        cobra(y and y["ea"] == d.FAMILIAR and y["area"] == a["equipe"]["Player1"]["area"], f"{q} nao ficou como convidado: {y and (y['area'], y['ea'])}")
    for g, (c, vale) in CONDICOES.items():
        cobra(bool(z["globais"].get(g, 0)) == vale, f"{c} devia dar {'sim' if vale else 'nao'} para o roteiro do convidado")
    cobra(re.search(r"UVREF nono 0(?:\.0)? espera [1-9]", log), f"com 7o e 8o, o 9o nao devia ter o botao: {re.findall(r'UVREF nono .*', log)}")
    classes = re.findall(r"UVREF classes (.*)", log)
    cobra(classes and "classe 0 " not in classes[0], f"a classe viva nao voltou (a barra de acoes sai dela): {classes}")
    ruim += re.findall(r"UVREF ERRO (.*)", log) + re.findall(r"UVCONV vaga.*", log)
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
        if not convidados.serve(a.copia) or "uvConvConvida" not in (a.copia / "override" / "ui.menu").read_text(encoding="utf-8", errors="replace"):
            sys.exit("a copia nao tem o componente 1650, ou a biblioteca nao conhece o executavel dela")
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
        alvo = a.copia / "override" / "uvcond.bcs"
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "uvcond.baf").write_text(ROTEIRO)
            w = subprocess.run(["weidu", "--no-exit-pause", "--log", f"{t}/w.log", "--out", t, f"{t}/uvcond.baf"], cwd=a.copia, capture_output=True, text=True, timeout=50)
            feito = Path(t) / "uvcond.bcs"
            if not feito.is_file():
                sys.exit("o roteiro nao compilou: " + (w.stdout + w.stderr)[-500:])
            alvo.write_bytes(feito.read_bytes())
        try:
            p.jogar(a, lua(), passos(), 5)
        finally:
            alvo.unlink(missing_ok=True)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"(?:UVREF (?:ia|lista|quantos|lugar|barra|classes|nono|ERRO)|UVCONV).*", log), sep="\n")
    lidas = {}
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        lidas[nome] = p.ler(s)
    ruim = comparar(lidas, log)
    print(*ruim or ["os dois entram como 7o e 8o pela tela do jogo, ninguem sai, e os roteiros os contam como da equipe"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
