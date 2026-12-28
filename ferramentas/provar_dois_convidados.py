#!/usr/bin/env python3
"""provar_dois_convidados.py - P227/P228/P231, numa COPIA: com 6 na equipe, o Minsc e a Dynaheir juntos como CONVIDADOS (alianca de familiar).

Pergunta o que o MOTOR deixa fazer com os dois: clique seleciona um so, a ordem de andar vale, a barra mostra as acoes, a magia dela abre,
a selecao de todos leva os 8, e os dois sobrevivem a viagem e ao save. Nao prova conversa nem missao.
Uso: python3 ferramentas/provar_dois_convidados.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~3 min)
Saida 0 = tudo isso; 1 = algo diferente; 2 = a partida nao acabou. As fotos (barra, magias) se olham a mao.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

DOIS = {"MINSC": "MINSC4", "DYNAHEIR": "DYNAHE4"}
PARADAS = ("antes", "juntos", "ordens", "longe")
FAMILIAR = 3
RUA = {"MINSC": (1010, 730), "DYNAHEIR": (1230, 560)}  # rua aberta da BG2600, ao lado da equipe do save-base
PES = "640,359"  # a camera centrada nele. O motor so acerta quem e clicado na elipse dos PES (CGameSprite::IsOver): no corpo o clique vira chao
RETRATO1 = "795,550"  # so o protagonista selecionado: sem isso um clique errado leva a equipe toda
BARRA = """
function uvBarra(nome)
  local t = {}
  for i = 0, 11 do t[#t + 1] = i .. '=' .. tostring(buttonArray:GetButtonSequence(i)) .. (buttonArray:GetButtonEnabled(i) and '' or '(apagado)') end
  uvLog('barra ' .. nome .. ' ' .. table.concat(t, ' '))
end
"""


def fases():
    """[(ms de folga DEPOIS, Lua)]"""
    ev = r.eval_
    salva = ev("SaveGame(1)")

    def em(quem, *acoes):
        return " ".join(ev(f'ActionOverride("{quem}",{a})') for a in acoes)

    def olha(quem):
        x, y = RUA[quem]
        return (16000, em(quem, "ClearActions(Myself)", f"JumpToPoint([{x}.{y}])") + " " + ev(f'MoveViewPoint([{x}.{y}],INSTANT)'))
    cria = " ".join(f"C:CreateCreature('{f}') " + em(q, "SetNumTimesTalkedTo(1)", "ClearActions(Myself)") for q, f in DOIS.items())
    vira = " ".join(em(q, "MakeGlobalOverride()", "ChangeEnemyAlly(Myself,FAMILIAR)", "AddFamiliar()", "ChangeAIScript(\"\",OVERRIDE)", "ChangeAIScript(\"\",CLASS)",
                       "ChangeAIScript(\"\",RACE)", "ChangeAIScript(\"\",GENERAL)", "ChangeAIScript(\"\",DEFAULT)") for q in DOIS)
    poe = " ".join(em(q, f"JumpToPoint([{x}.{y}])") for q, (x, y) in RUA.items())
    return [(6000, salva), (3000, cria), (4000, vira + " " + poe), (6000, p.OLHA + salva),
            olha("MINSC"), (1000, "uvBarra('MINSC')"), olha("DYNAHEIR"), (6000, "uvBarra('DYNAHEIR') buttonArray:OnLButtonPressed(uvMagia or 0)"), (1000, "uvBarra('lista')"),
            (6000, salva), (20000, "game:SelectAll() uvC:MoveToArea('BG2300')"), (6000, p.OLHA + salva), (1000, "uvLog('fim')")]


def lua():
    return r.MOTOR + BARRA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "
    return (v.ABRE + fase(1) + "saves:antes,1 " + fase(4) + "espera:2 foto:juntos saves:juntos,2 "
            + fase(5) + f"espera:2 foto:mira clique:{RETRATO1} espera:1 clique:{PES} espera:1 foto:minsc clique:720,300 espera:4 foto:minsc-andou "
            + fase(7) + f"espera:2 clique:{RETRATO1} espera:1 clique:{PES} espera:1 foto:dynaheir "
            + fase(8) + "espera:2 foto:lista " + fase(10) + "espera:3 saves:ordens,3 " + fase(12) + "espera:3 foto:longe saves:longe,0").split()


def comparar(s, log):
    ruim, a = [], s["antes"]["equipe"]

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)
    cobra(len(a) == 6, f"antes: a equipe devia ter 6, tem {len(a)}")
    for quando in PARADAS[1:]:
        eq = s[quando]["equipe"]
        cobra(set(eq) == set(a), f"{quando}: a equipe mudou: {sorted(eq)}")
        for q in DOIS:
            x = next((x for n, x in s[quando]["fora"].items() if n.upper() == q), None)
            cobra(x and x["ea"] == FAMILIAR and x["area"] == eq.get("Player1", {}).get("area"), f"{quando}: {q} devia estar junto como convidado: {x and (x['area'], x['ea'])}")
    cobra(s["longe"]["equipe"].get("Player1", {}).get("area") == "BG2300", "longe: a equipe nao viajou")
    for erro in re.findall(r"UVREF ERRO (.*)", log):
        ruim.append("Lua: " + erro)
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
        p.jogar(a, lua(), passos(), 5)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"UVREF (barra .*)", log), sep="\n")
    lidas = {}
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        x = lidas[nome] = p.ler(s)
        print(nome, len(x["equipe"]), "na equipe em", x["equipe"].get("Player1", {}).get("area"), "|", {n: (y["area"], y["ea"], len(y["itens"])) for n, y in x["fora"].items() if n.upper() in DOIS})
    ruim = comparar(lidas, log)
    print(*ruim or ["6 na equipe e os dois convidados juntos na selecao, na viagem e no save"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
