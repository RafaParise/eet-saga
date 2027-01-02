#!/usr/bin/env python3
"""provar_conversas_iwd_49.py - o conserto conversas_iwd_49.d (besta de Bren Muller) compila na conversa de um JOGO e muda so o que diz? (P82, 02/01/2027)

Mesma miniatura da 48, nada escrito no jogo. Uso: python3 provar_conversas_iwd_49.py [JOGO]      (sem JOGO: ~/Jogos/_prova-zero; ~10 s)
Saida 0 = as seis respostas tinham o defeito e mudaram, e nada mais; 1 = nao; 2 = o jogo ja tem o conserto, ou falta arquivo. Nao prova a partida.
"""
import os
import sys
from pathlib import Path

import provar_conversas_iwd_48 as base

NOVAS = ('TakePartyItem("lxbowbm")', 'DestroyItem("lxbowbm")', 'GiveItemCreate("cdxbowbm",Player1,0,0,0)')
base.D = Path(os.environ.get("CONVERSAS_49_D") or base.AQUI / "conversas_iwd_49.d")
base.CONVERSAS = ("dplanar",)
base.ESPERADO = {"dplanar": ([a for a in NOVAS for _ in range(6)], ['TransformItem("lxbowbm","cdxbowbm")'] * 6)}
base.JA = ("dplanar", NOVAS[2])

if __name__ == "__main__":
    sys.exit(base.provar(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Jogos/_prova-zero"))
