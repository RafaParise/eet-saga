#!/usr/bin/env python3
"""provar_volta_curta.py - numa COPIA: so o trecho em que a volta do Icewind Dale 1 travou (27/12: com familiares e sem convidados, 3 de 3): da taverna id1006 pela cena idtoEET (P34, P82; pc-linux)

Sem a ida nem as conversas: chama os familiares pedidos, vai a taverna, dispara a cena como o id1105 faz e ve se ela chega ao fim (FROM_IWD_PARTY_GOLD = 0).
Uso: ~/.cache/eet-vaga.sh python3 provar_volta_curta.py COPIA DESTINO --donos 012 [--convidados] [--cena NOME] [--morto N [--longe]]      ~1 min e meio
  --donos: quem chama familiar: 0 = protagonista, 1 e 2 = os dois criados; vazio = ninguem
Saida 0 = passou; 1 = travou; 2 = sem prova
"""
import argparse
import sys
from pathlib import Path

import provar_ida_ao_vale as t

E = t.r.eval_
# no Icewind Dale a partida segue com o protagonista morto, e a cena da volta (o ator e ele) so ressuscita os jogadores 2 a 6 (lido em 29/12)
def morre(quem, longe=False, ergue=""):
    """quem cai na taverna; longe = cai em outra area e a equipe volta sem ele, que fica sem area. ergue = acao que o levanta antes da cena"""
    vai = lambda a: (9000, f"game:SelectAll() uvC:MoveToArea('{a}')")  # noqa: E731
    x = [*([vai("ID1000")] if longe else []), (9000, E(f"ActionOverride(Player{quem},Kill(Myself))")), *([vai("ID1006")] if longe else []), (2000, "uvLog('morreu ' .. (worldDeathStr and 1 or 0)) uvLog('morto.')")]
    return [*x, (6000, E(ergue)), (2000, "uvLog('ergueu')")] if ergue else x


def fases(donos, convidados, cena="IDTOEET", kivan=False, morto=0, longe=False, ergue=""):
    x = t.extras(convidados, bool(donos))
    k = next(i for i, (_, f) in enumerate(x) if "SPWI123" in f) if donos else None
    if donos:
        chama = [f for i, f in enumerate(x[k:k + 3]) if str(i) in donos]
        x = [*x[:k], *chama, *x[k + 3:]]
    else:
        x = [f for f in x if f[1]]
    if kivan:  # equipe de seis, como nas voltas que travaram
        x = [(5000, "C:CreateCreature('kivan6') " + E('ActionOverride("Kivan",JoinParty())')), *x]
    marca = " ".join(E(f'SetGlobal("{n}","GLOBAL",{v})') for n, v in {"PARTY_IN_ICEWIND_DALE": 1, "UVTEMPO": 1, "FC_GLOBAL_IWD_VARIABLE": 4, "CHAPTER_BREAK_0": 1, "IWD_CHAPTER": 6, "Know_Hrothgar": 1, "UVCHEGA1": 4, "UVCHEGOU1": 1}.items())
    return [*x, (3000, marca + " " + E('SetGlobal("CDOpeningCut","ID1006",1)') + " game:SelectAll() uvC:MoveToArea('ID1006')"), (9000, "uvLog('na taverna.')"), *(morre(morto, longe, ergue) if morto else []),
            (3000, " ".join(E(f'SetGlobal("{g}","GLOBAL",1)') for g in t.vi.ROTAS[False]["fim"]) + " uvLog('parte.') " + E("ClearAllActions()") + " " + E("StartCutSceneMode()") + " " + E(f'StartCutScene("{cena}")')), (4000, "uvLog('fim')")]


def lua(*a):
    return t.r.MOTOR + t.vi.conv.FALA + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases(*a)) + "}\n"


PASSOS = "log:UVREF.na.taverna[.] espera:2 foto:taverna @log:UVREF.parte[.] espera:12 foto:passagem espera:22 foto:depois"


def julgar(log, caiu=False):
    if caiu and "UVREF parte." not in log:
        return "CAIU: o jogo fechou antes da cena"
    if "UVREF parte." not in log:
        return "SEM PROVA: a cena nao comecou"
    d = log[log.index("UVREF parte."):]
    if caiu:
        return "CAIU: o jogo fechou durante a cena"
    # sem a ida o lugar de passagem nao tem o que devolver e a equipe fica parada nele: o que se mede e so se a cena acabou, porque nas voltas que travaram ela nao acaba
    return "passou" if "FROM_IWD_PARTY_GOLD,m_nValue=0" in d else f"TRAVOU: a cena nao acabou; chegou ao lugar de passagem {'sim' if 'UVLUGAR,m_nValue=129' in d else 'nao'}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--donos", default="012")
    ap.add_argument("--convidados", action="store_true")
    ap.add_argument("--kivan", action="store_true", help="o sexto da equipe")
    ap.add_argument("--morto", type=int, default=0, help="qual jogador (1 a 6) morre antes da cena")
    ap.add_argument("--longe", action="store_true", help="ele morre em outra area e a equipe volta sem ele")
    ap.add_argument("--ergue", default="", help="acao que o levanta antes da cena")
    ap.add_argument("--cena", default="IDTOEET")
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    a = ap.parse_args(argv)
    t.p.jogar(a, lua(a.donos, a.convidados, a.cena, a.kivan, a.morto, a.longe, a.ergue), (t.v.ABRE + PASSOS.replace("@", "log:UVREF.morto[.] foto:morto " if a.morto else "")).split(), 4)
    log = (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace")
    r = julgar(log, "(o jogo morreu)" in log)
    print(f"familiares de {a.donos or 'ninguem'}, convidados {'sim' if a.convidados else 'nao'}, cena {a.cena}, {'seis' if a.kivan else 'cinco'} na equipe{f', jogador {a.morto} morto' + ' longe' * a.longe if a.morto else ''}: {r}")
    return 0 if r == "passou" else 2 if r.startswith("SEM") else 1


if __name__ == "__main__":
    sys.exit(main())
