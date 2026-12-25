#!/usr/bin/env python3
"""provar_fichas.py - P58 a P60, numa COPIA com os componentes 650 e 660: fotografa guardas de capacete variado e um mago que ganhou magias lutando (~1,5 min).

Uso: python3 ferramentas/provar_fichas.py COPIA_DO_JOGO DESTINO [--grupo A,B,C] [--mago ARQUIVO]
Olhar: grupo.png (capacetes diferentes) e luta1.png a luta4.png (o registro do jogo diz que magia ele lancou). Saida = a do foto_jogo.py; a foto se confere a olho.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as f  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("copia")
ap.add_argument("destino")
ap.add_argument("--grupo", required=True)
ap.add_argument("--mago", default="edion")
a = ap.parse_args()
if not Path(a.copia).resolve().name.startswith("_prova"):
    sys.exit("so em copia _prova-*")
fala = "tecla:1 espera:0.4 tecla:Return espera:0.4 " * 8
nomes = a.grupo.split(",")
# a linha do console corta por volta de 400 letras: dois por linha, criados ao lado do jogador
def perto(n):
    return f"C:Eval('CreateCreatureObject(\"{n}\",Player1,0,0,0)')"


consoles = [" ".join(map(perto, nomes[i:i + 2])) for i in range(0, len(nomes), 2)]
grupo = " ".join(f"console:{i + 1} espera:0.6" for i in range(len(consoles)))
consoles += [perto(a.mago), f"C:Eval('ActionOverride(\"{a.mago}\",Enemy())')"]
k = len(consoles)
passos = (f"{f.MENU} {f.CRIAR} heroi:4 {f.APARENCIA} {f.JOGAR} {fala} {grupo} espera:2 tecla:ctrl+space espera:2 foto:grupo tecla:ctrl+space espera:0.6 "
          f"console:{k - 1} espera:1 console:{k} espera:0.6 tecla:ctrl+space espera:2 foto:luta1 espera:4 foto:luta2 espera:4 foto:luta3 espera:5 foto:luta4").split()
args = [a.copia, a.destino, *passos]
for c in consoles:
    args += ["--console", c]
sys.exit(f.main(args))
