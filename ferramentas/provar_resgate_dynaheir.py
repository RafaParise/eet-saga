#!/usr/bin/env python3
"""provar_resgate_dynaheir.py - P227, o exemplo do Rafael, numa COPIA com o 1650: com 6 na equipe, o Minsc entra de 7o e a Dynaheir de 8a, e ninguem vai embora.

Tudo pelas conversas do jogo e com os dois verdadeiros do save: o Minsc em Nashkel (BG4800) aceita ajuda e pede para entrar; na fortaleza gnoll (BG5100) a Dynaheir, que so agradece
"por Minsc" se ele estiver na equipe, pede para entrar; o botao da tela "quem sai?" leva cada um. Depois a equipe viaja, salva e carrega. O que a prova encurta: a viagem e a
caminhada (vai direto ao lado de cada um) e os gnolls (morrem pelo console).
Cobra: as mesmas 6 pessoas do comeco ao fim; os dois junto delas em cada parada, como convidados; o botao oferecendo 7o e depois 8o; a missao resolvida (HelpMinsc 2, sem DynaheirGone).
Uso: python3 ferramentas/provar_resgate_dynaheir.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~3 min)
Saida 0 = tudo isso; 1 = algo diferente; 2 = a partida nao acabou. Fotos a olhar: setimo, oitavo, resgate, viagem, carregou.
"""
import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_saida_convidado as s  # noqa: E402
import provar_volta as v  # noqa: E402

DOIS = ("MINSC", "DYNAHEIR")
PARADAS = ("antes", "resgate", "viagem")
FAMILIAR = 3
# a resposta de quem aceita os dois; sem nenhuma destas, a ultima
FALA = """
function uvFala()
  local t = Infinity_GetClockTicks()
  if t - uvD < 700 then return '' end
  uvD, uvAbriu = t, true
  local n = #worldPlayerDialogChoices
  if n == 0 then worldScreen:StepDialog() return '' end
  for i = 1, n do
    local x = tostring(worldPlayerDialogChoices[i].text)
    if x:find('donzela em perigo') or x:find('em minha companhia') then n = i end
  end
  uvLog('responde ' .. tostring(worldPlayerDialogChoices[n].text))
  worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[n].marker)
  return ''
end
function uvNovo() return '000000001-(Abdel)-Gravação-Rápida-3' end
"""


def fases():
    """[(ms de folga DEPOIS, so no mundo?, Lua)]"""
    ev = r.eval_

    def perto(x, y):
        return " ".join(ev(f"ActionOverride(Player{i},JumpToPoint([{x + 40 * (i % 3)}.{y + 40 * (i // 3)}]))") for i in range(1, 7)) + " " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)")

    def fala(q):
        """pelo lado de quem entra: a ordem dada ao heroi nao abre nada (26/12). Dialogue conta a fala, como o clique; se nao abrir, a outra forma, e o log diz qual foi"""
        outra = "if not uvAbriu then uvLog('segunda forma') " + ev(f'ActionOverride("{q}",StartDialogNoSet(Player1))') + " end"
        return (2000, True, "uvAbriu = false " + ev(f'ActionOverride("{q}",JumpToObject(Player1))')), (6000, True, ev(f'ActionOverride("{q}",Dialogue(Player1))')), (15000, False, outra)
    mata = " ".join([ev("Kill(NearestEnemyOf(Player1))")] * 10)
    leva = (1000, False, "uvLog('botao ' .. uvConvPode())"), (3000, False, "uvConvConvida()")
    return [(4000, True, ev("SaveGame(1)")), (12000, True, "game:SelectAll() uvC:MoveToArea('BG4800')"),  # 1 2
            (3000, True, perto(3340, 1990)), *fala("MINSC"), *leva, (500, True, "uvQuem('setimo')"),  # 3 a 9
            (12000, True, "game:SelectAll() uvC:MoveToArea('BG5100')"), (3000, True, perto(2480, 1480)), (3000, True, mata), (3000, True, mata),  # 10 a 13
            *fala("DYNAHEIR"), *leva, (500, True, "uvQuem('oitavo')"), (5000, True, p.OLHA + ev("SaveGame(1)")),  # 14 a 20
            (12000, True, "game:SelectAll() uvC:MoveToArea('BG4800')"), (5000, True, p.OLHA + ev("SaveGame(1)")), (12000, True, "loadScreen:LoadGame(uvNovo())"),  # 21 a 23
            (3000, True, "uvQuem('carregou')"), (1000, False, "uvLog('fim')")]  # 24 25


def lua():
    return r.MOTOR + FALA + s.TIRA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fases()) + "}\n"


def passos():
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "

    def carrega(i):
        return fase(i).replace("log:", "pula:")
    return (v.ABRE + fase(1) + "saves:antes,1 " + carrega(3) + fase(7) + "foto:setimo " + fase(9) + carrega(11) + fase(17) + "foto:oitavo " + fase(20) + "espera:3 foto:resgate saves:resgate,2 "
            + carrega(22) + "espera:3 foto:viagem saves:viagem,3 " + carrega(24) + "espera:1 foto:carregou").split()


def comparar(lidas, log):
    ruim = []

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)
    seis = set(lidas["antes"]["equipe"])
    cobra(len(seis) == 6, f"a partida devia comecar com 6 na equipe: {sorted(seis)}")
    for nome, area in (("resgate", "BG5100"), ("viagem", "BG4800")):
        x = lidas[nome]
        cobra(set(x["equipe"]) == seis, f"{nome}: a equipe mudou: {sorted(x['equipe'])}")
        cobra(all(d["area"] == area for d in x["equipe"].values()), f"{nome}: a equipe devia estar em {area}")
        fora = {n.upper(): d for n, d in x["fora"].items()}
        for q in DOIS:
            d = fora.get(q)
            cobra(d and (d["area"], d["ea"]) == (area, FAMILIAR), f"{nome}: {q} devia estar em {area} como convidado: {d and (d['area'], d['ea'])}")
        cobra(x["globais"].get("helpminsc") == 2 and not x["globais"].get("dynaheirgone"), f"{nome}: a missao nao ficou resolvida com ela na equipe")
    cobra(re.findall(r"UVREF botao (\d+)", log) == ["7", "8"], f"a tela devia oferecer o 7o e depois o 8o lugar: {re.findall(r'UVREF botao (.*)', log)}")
    for rotulo, n in (("setimo", 1), ("oitavo", 2), ("carregou", 2)):
        m = re.search(rf"UVREF {rotulo} (\d+)", log)
        cobra(m and int(m[1]) == n, f"{rotulo}: deviam ser {n} convidados: {m and m[0]}")
    return ruim + re.findall(r"UVREF ERRO (.*)", log)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not convidados.serve(a.copia) or "uvConvAbreEscolha" not in (a.copia / "override" / "ui.menu").read_text(encoding="utf-8", errors="replace"):
            sys.exit("a copia nao tem o componente 1650, ou a biblioteca nao conhece o executavel dela")
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
        p.jogar(a, lua(), passos(), 5)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"(?:UVREF (?:setimo|oitavo|carregou|botao|responde|ERRO)|UVCONV).*", log), sep="\n")
    lidas = {}
    for nome in PARADAS:
        x = v.ultimo(a.destino / "partida" / nome)
        if not x:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        lidas[nome] = p.ler(x)
        print(nome, {q: d["area"] for q, d in lidas[nome]["equipe"].items()}, {n: (d["area"], d["ea"]) for n, d in lidas[nome]["fora"].items() if n.upper() in DOIS})
    ruim = comparar(lidas, log)
    print(*ruim or ["o resgate com os 8: o Minsc de 7o, a Dynaheir de 8a, os seis continuam, e viajam, salvam e carregam juntos"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
