#!/usr/bin/env python3
"""ver_figuras.py SAIDA.png CLASSE(F,C,T,W) ARMADURA(1-4) [S1,D1,H0]: as figuras das racas novas lado a lado, com arma, escudo e elmo por cima, SEM instalar nada (P119)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gerar_corpos import *
import gerar_corpos as gc
f=g.Fonte(str(Path.home()/'Jogos/_prova-iwd2ui'),corpos=False)
pal=g.tinge([(0,0,0)]*256,g.degrades(f))
saida,letra,nivel=sys.argv[1:4]; armas=sys.argv[4].split(',') if len(sys.argv)>4 else []
ns=[n for n in FIGURAS if {'C':'B','F':'B'}.get(letra,letra) in SO[n]]
z,w,h=2,140,185
o=Image.new('RGB',(w*z*((len(ns)+1)//2),h*z*2))
for i,n in enumerate(ns):
    t=np.full((h,w,3),(70,80,70),np.uint8)
    for b in [figura(f,n,letra,nivel)]+[arma_da_figura(f,n,a) for a in armas]:
        for k,q in enumerate(le_quadros(b)[0][:2]): poe(t,q,pal,5,20+80*k)
    x,y=i//2*w*z,i%2*h*z
    o.paste(Image.fromarray(t).resize((w*z,h*z),0),(x,y)); ImageDraw.Draw(o).text((x+4,y+4),f'{n} {letra}{nivel}',fill='yellow')
o.save(saida)
