#!/usr/bin/env python3
"""provar_companheiros.py - leva o Kivan do BG1 ao BG2 numa COPIA e fotografa (componente 4 do univo_continuidade; ~3 min).

Uso: python3 ferramentas/provar_companheiros.py COPIA_DO_JOGO DESTINO [--edwin | --mkhiin]
--edwin prova o componente 3: ele vai ao lugar dele no BG2 (AR0304) e a mochila-depois tem de ser igual a mochila-antes.
Recruta em Candlekeep, da XP e uma espada de marca, roda a captura do proprio EET (K#TELBGT) e vai a Coroa de Cobre.
ficha-antes.png e ficha-depois.png tem de mostrar a mesma XP e os mesmos niveis; as duas mochilas, os mesmos itens.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as f  # noqa: E402

QUEM = {"--kivan": ("Kivan", "kivan6", "AR0406", (1480, 1914), 2), "--mkhiin": ("Mkhiin", "bdmkhi7", "AR0406", (1544, 1770), 1),
        "--edwin": ("Edwin", "edwin7_", "AR0304", (852, 340), 0)}
modo = sys.argv[3] if len(sys.argv) == 4 else "--kivan"
if len(sys.argv) not in (3, 4) or modo not in QUEM or not Path(sys.argv[1]).is_dir():
    sys.exit(__doc__)
nome, ficha, area, (x, y), resposta = QUEM[modo]  # resposta 0 = entra direto, sem a conversa
FALA = "tecla:1 espera:0.4 tecla:Return espera:0.4 "
CONSOLE = [f"C:CreateCreature('{ficha}')",
           f"C:Eval('ActionOverride(\"{nome}\",JoinParty())') C:Eval('AddXPObject(\"{nome}\",12345)') C:Eval('GiveItemCreate(\"sw1h01\",\"{nome}\",1,0,0)')",
           "C:CreateCreature('K#TELBGT')", f"C:MoveToArea('{area}')",
           f"C:Eval('ActionOverride(Player1,JumpToPoint([{x}.{y + 46}]))') C:Eval('MoveViewPoint([{x}.{y}],INSTANT)') "
           + (f"C:Eval('ActionOverride(\"{nome}\",StartDialogueNoSet(Player1))')" if resposta else f"C:Eval('ActionOverride(\"{nome}\",JoinParty())')")]
CONVERSA = f"tecla:{resposta} espera:0.7 tecla:Return espera:1 foto:resposta tecla:1 espera:0.7 tecla:Return espera:2 " if resposta else ""


def fotos(quando, retrato):
    return (f"clique:LEFT_SIDEBAR/16306 espera:1.5 clique:1248,{retrato} espera:1.5 foto:ficha-{quando} "
            f"clique:LEFT_SIDEBAR/16307 espera:1.5 clique:1248,{retrato} espera:1.5 foto:mochila-{quando} ")


PASSOS = (f"{f.MENU} {f.CRIAR} heroi:4 {f.APARENCIA} {f.JOGAR} console:1 espera:1 console:2 espera:3 foto:recrutado " + fotos("antes", 145)
          + "tecla:Escape espera:1 console:3 espera:9 tecla:Escape espera:3 tecla:Escape espera:8 foto:masmorra " + FALA * 14
          + "console:4 espera:8 tecla:ctrl+space espera:1 foto:chegada console:5 espera:3 foto:conversa " + CONVERSA + "foto:equipe "
          + fotos("depois", 225)).split()
args = [sys.argv[1], sys.argv[2], *PASSOS]
for c in CONSOLE:
    args += ["--console", c]
sys.exit(f.main(args))
