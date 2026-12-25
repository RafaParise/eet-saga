#!/usr/bin/env python3
"""provar_masmorra.py - joga a captura SoD > BG2 numa COPIA e fotografa os escombros da AR0700 (componente 2 do univo_continuidade; ~2,5 min).

Uso: python3 ferramentas/provar_masmorra.py COPIA_DO_JOGO DESTINO   (a foto bau.png tem de mostrar cajado, espada, elmo, bolsa e o ouro)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as f  # noqa: E402

if len(sys.argv) != 3 or not Path(sys.argv[1]).is_dir():
    sys.exit(__doc__)
P=f"{f.MENU} {f.CRIAR} heroi:4 {f.APARENCIA} {f.JOGAR}"
fala="tecla:1 espera:0.5 tecla:Return espera:0.5 "*14
passos=(P+" console:1 espera:1 console:2 espera:15 tecla:Escape espera:3 tecla:Escape espera:8 "+fala+
 "foto:masmorra console:3 espera:7 tecla:ctrl+space espera:1 foto:chegada "
 "console:4 espera:1 foto:fala tecla:ctrl+space espera:3 tecla:5 espera:1 tecla:Return espera:1 tecla:5 espera:1 tecla:Return espera:1 foto:perto clique:394,225 espera:3 foto:bau clique:410,240 espera:2 foto:bau2").split()
cons=["C:CreateItem('sw1h01') C:CreateItem('helm01') C:CreateItem('bag01') C:AddGold(4321)","C:MoveToArea('AR0602')","C:MoveToArea('AR0700')",
 "C:SetGlobal('CutScene01','AR0700',5) C:Eval('ActionOverride(Player1,JumpToPoint([2744.906]))') C:Eval('MoveViewPoint([2760.906],INSTANT)')"]
a=[sys.argv[1],sys.argv[2]]+passos
for c in cons: a+=["--console",c]
sys.exit(f.main(a))
