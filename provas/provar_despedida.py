#!/usr/bin/env python3
"""provar_despedida.py - numa COPIA: quem sai da equipe se despede sozinho quando ha familiares? (P177; pc-linux, 27/12/2026)
Na volta do Vale com familiares a conversa do Kivan dispensado nao abriu (b7, b8), sem eles abriu (c1). Aqui sem viagem: o Kivan entra na equipe de cinco, sai, e se espera a conversa 8 s.
Uso: ~/.cache/eet-vaga.sh python3 provar_despedida.py COPIA DESTINO --donos 012 [--convidados] [--tela]      ~1 min e meio
  --donos: quem chama familiar (0 = protagonista); vazio = ninguem      --tela: sai pela janela de reorganizar a equipe, como o jogador faz, e nao por LeaveParty()
Saida 0 = a conversa abriu, parado ou assim que o protagonista anda; 1 = nao abriu; 2 = sem prova
"""
import argparse
import sys
from pathlib import Path

import provar_ida_ao_vale as t
import provar_volta_curta as c
import provar_saida_convidado as sc  # noqa: E402  (a EET ja esta no caminho)

E = t.r.eval_
MATA = " ".join(E(f'ActionOverride("{q}",Kill(NearestEnemyOf(Myself)))') for q in ("UVT0", "UVT1", "UVT2"))  # o gnoll nao tem nome de roteiro: Kill("GNOLL") nada fazia (27/12)
INIMIGO = "GNOLL"  # aguenta alguns golpes; o nome do roteiro e o do arquivo
# a estrada diante da estalagem de Candelaria, onde o save-base comeca; MoveToOffset nao tira o protagonista do lugar (desp/012+g+b, 27/12, 3h42)
ANDA = " ".join(E(f"ActionOverride(Player{i},MoveToPoint([{1370 + 20 * i}.{520 + 12 * i}]))") for i in range(1, 6))


def fases(donos, convidados, tela, longe=False, sai_quem="KIVAN", onde=""):
    x = [f for f in c.fases(donos, convidados, kivan=True) if "ID1006" not in f[1] and "na taverna" not in f[1] and "StartCutScene" not in f[1] and "uvLog('fim')" not in f[1]]
    # a janela abre pela ficha do personagem; tudo no mesmo passo, porque o relogio da prova so anda na tela do mundo
    sai = [(2500, "e:SelectEngine(characterScreen) characterScreen:OnReformPartyButtonClick()"), (1500, "uvLog('sai.') uvFalas = 0 uvSai('" + sai_quem + "')"), (1500, "worldScreen:OnPickPartyDoneButtonClick()")] if tela else [(1500, "uvLog('sai.') uvFalas = 0 " + E(f'ActionOverride("{sai_quem}",LeaveParty())'))]
    perto = E(f'ActionOverride("{sai_quem}",JumpToObject(Player1))') + " game:SelectAll() game:CenterOnGroupLeader()"  # sem isto ele nasce do outro lado do castelo e ainda vem andando (desp/012, 27/12)
    # as duas condicoes da sessao da EET (27/12, 09h45): em combate a conversa espera a luta acabar; dentro do Icewind Dale ela nao vem
    antes = {"": [], "combate": [(2500, " ".join(f"C:CreateCreature('{INIMIGO}')" for _ in range(2)) + " " + " ".join(E(f'ActionOverride("UVT{i}",Attack(NearestEnemyOf(Myself)))') for i in range(3)))], "norte": [(12000, "C:MoveToArea('ID1000')"), (3000, perto)]}[onde]
    if onde == "combate":
        return [*x, (3000, perto), (4000, "uvLog('junto.')"), *antes, *sai, (6000, "uvLog('luta ' .. uvFalas .. '.') " + MATA), (1500, MATA), (1500, MATA), (18000, "uvLog('esperou.')"),
                (1000, "uvLog('anda ' .. uvFalas .. '.')"), (1000, "uvLog('falas ' .. uvFalas .. '.')")]
    if onde == "norte":
        return [*x, *antes, (4000, "uvLog('junto.')"), *sai, (12000, "uvLog('esperou.')"), (1000, "uvLog('anda ' .. uvFalas .. '.')"), (1000, "uvLog('falas ' .. uvFalas .. '.')")]
    return [*x, *([(6000, E("ActionOverride(Player1,MoveToPoint([1370.520]))"))] if longe else []), (3000, perto), (4000, "uvLog('junto.')"), *sai, (8000, "uvLog('esperou.')"), (9000, "uvLog('anda ' .. uvFalas .. '.') " + ANDA), (1000, "uvLog('falas ' .. uvFalas .. '.')")]


def lua(*a):
    return t.r.MOTOR + t.vi.conv.FALA + t.MENUS + sc.TIRA + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO if 'Party(' not in x and 'uvSai' not in x and 'ReformParty' not in x and 'PickParty' not in x else ''}{x} end}},\n" for ms, x in fases(*a)) + "}\n"


PASSOS = "log:UVREF.junto[.] foto:junto log:UVREF.sai[.] espera:4 foto:saiu log:UVREF.falas foto:fim"


def julgar(log, onde=""):
    if onde == "combate" and "UVREF falas " in log and "UVREF luta 0." not in log:
        return "ABRIU NO MEIO DA LUTA"
    if "UVREF sai." not in log or "UVREF falas " not in log:
        return "SEM PROVA: a partida nao chegou ao fim"
    if "UVREF escolha " in log and "UVREF tirou " not in log or "UVREF vaga " in log:  # ate 27/12, 9h, tirava a vaga 5, vazia: "pela tela, NAO ABRIU" era o Kivan ainda na equipe
        return "SEM PROVA: ninguem saiu da equipe"
    if "UVREF falas 0." in log:
        return "NAO ABRIU"
    return "abriu quando o protagonista andou" if "UVREF anda 0." in log else "abriu sozinha"  # cercado por convidados e familiares ele nao chega perto; a fala fica na fila dele (memoria, 27/12)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--donos", default="012")
    ap.add_argument("--convidados", action="store_true")
    ap.add_argument("--tela", action="store_true")
    ap.add_argument("--longe", action="store_true", help="o protagonista se afasta dos outros antes: separa o aperto (nove corpos em volta) de defeito")
    ap.add_argument("--sai", default="KIVAN", help="quem sai; com --convidados, MINSC ou DYNAHEIR saem como CONVIDADOS")
    ap.add_argument("--onde", default="", choices=["", "combate", "norte"])
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    a = ap.parse_args(argv)
    t.p.jogar(a, lua(a.donos, a.convidados, a.tela, a.longe, a.sai, a.onde), (t.v.ABRE + PASSOS).split(), 4)
    r = julgar((a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace"), a.onde)
    print(f"familiares de {a.donos or 'ninguem'}, convidados {'sim' if a.convidados else 'nao'}, {'pela tela' if a.tela else 'por comando'}{', longe do grupo' if a.longe else ''}, sai {a.sai}{', ' + a.onde if a.onde else ''}: {r}")
    if a.onde == "norte":  # la o certo e calar
        return {"NAO ABRIU": 0, "abriu sozinha": 1, "abriu quando o protagonista andou": 1}.get(r, 2)
    return {"ABRIU NO MEIO DA LUTA": 1, "abriu sozinha": 0, "abriu quando o protagonista andou": 0, "NAO ABRIU": 1}.get(r, 2)


if __name__ == "__main__":
    sys.exit(main())
