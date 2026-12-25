#!/usr/bin/env python3
"""provar_convidado.py - P33, numa COPIA: com 6 na equipe, a Neera do BG1 acompanha como CONVIDADA (alianca de familiar, sem ocupar vaga).

Confere nos saves: continuam 6 na equipe, ela muda de area junto, volta da recarga, e ao ser dispensada fica com a ficha igual e fora da lista de familiares.
So prova que o MOTOR aguenta: a conversa que convida e as condicoes da missao (InParty) sao do componente, provadas a parte.
Uso: python3 ferramentas/provar_convidado.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~2 min)
Saida 0 = tudo isso; 1 = algo diferente; 2 = a partida nao acabou.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

QUEM, FICHA = "NEERA", "NEERA6"
PARADAS = ("antes", "juntos", "longe", "recarregou", "dispensada")
FAMILIAR, NEUTRO = 3, 128


def fases():
    """[(ms de folga DEPOIS, Lua)]"""
    ev = r.eval_
    salva = ev("SaveGame(1)")

    def ela(acao):
        return ev(f'ActionOverride("{QUEM}",{acao})')
    return [(6000, salva), (3000, f"C:CreateCreature('{FICHA}') " + ela('SetGlobal("NEERA_MEETING","LOCALS",1)')),
            (3000, " ".join(map(ela, ("MakeGlobalOverride()", "ChangeEnemyAlly(Myself,FAMILIAR)", "AddFamiliar()")))),
            (6000, p.OLHA + salva), (12000, "game:SelectAll() uvC:MoveToArea('BG2300')"), (6000, p.OLHA + salva), (12000, "loadScreen:LoadGame(uvNovo())"),
            (6000, p.OLHA + salva), (3000, " ".join(map(ela, ("RemoveFamiliar()", "ChangeEnemyAlly(Myself,NEUTRAL)")))), (6000, salva), (1000, "uvLog('fim')")]


def lua():
    return (r.MOTOR + "function uvNovo() return '000000001-(Abdel)-Gravação-Rápida-3' end\nuvP = {\n"
            + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n")


def passos():
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "
    # so 4 saves rapidos por partida: do 4o em diante espera por tempo
    return (v.ABRE + fase(1) + "saves:antes,1 " + fase(4) + "espera:2 foto:juntos saves:juntos,2 " + fase(6) + "espera:3 foto:longe saves:longe,3 "
            + fase(8) + "espera:3 foto:recarregou saves:recarregou,0 " + fase(10) + "espera:3 foto:dispensada saves:dispensada,0").split()


def comparar(s):
    """[defeitos] das cinco paradas"""
    ruim, a = [], s["antes"]["equipe"]

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)
    cobra(len(a) == 6, f"antes: a equipe devia ter 6, tem {len(a)}")
    for quando in PARADAS[1:]:
        eq, x = s[quando]["equipe"], s[quando]["fora"].get(QUEM)
        cobra(set(eq) == set(a), f"{quando}: a equipe mudou: {sorted(eq)}")
        cobra(x, f"{quando}: ela sumiu do save")
        if not x or "Player1" not in eq:
            continue
        cobra(x["area"] == eq["Player1"]["area"], f"{quando}: ela em {x['area']}, a equipe em {eq['Player1']['area']}")
        certa = NEUTRO if quando == "dispensada" else FAMILIAR
        cobra(x["ea"] == certa, f"{quando}: alianca {x['ea']}, devia ser {certa}")
        dela = s["juntos"]["fora"].get(QUEM) or x
        for campo in ("con", "itens"):
            cobra(x[campo] == dela[campo], f"{quando}: {campo} dela mudou: {dela[campo]} -> {x[campo]}")
    cobra(s["longe"]["equipe"].get("Player1", {}).get("area") == "BG2300", "longe: a equipe nao viajou")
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
    lidas = {}
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        x = lidas[nome] = p.ler(s)
        print(nome, len(x["equipe"]), "na equipe em", x["equipe"].get("Player1", {}).get("area"), "| ela:", x["fora"].get(QUEM))
    ruim = comparar(lidas)
    print(*ruim or ["convidada: 6 na equipe e ela junto na viagem, na recarga e na dispensa"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
