#!/usr/bin/env python3
"""hla_originais.py - P96, RASCUNHO (24/12/2026): poderes de alto nivel da copia contra o BG2 comprado, e o druida dos tres jogos. So le; ainda nao e portao."""
import sys; sys.path.insert(0,'ferramentas'); sys.dont_write_bytecode=True
import habilidades_originais as h
from pathlib import Path
from collections import Counter
o,f=h.abrir(Path.home()/'Jogos/_prova-iwd2ui',h.EET); b=o['BG2']
def lu(font):
    out={}
    for x in h.linhas(font.ler('luabbr','2da'))[1:]:
        if len(x)>1 and x[1]!='*':
            t=font.ler('lu'+x[1].lower(),'2da')
            out[x[0].upper()]=[tuple(y[1:]) for y in h.linhas(t)[1:]] if t else None
    return out
A,B=lu(b),lu(f)
print(len(A),len(B),[k for k in A if k not in B])
print(h.linhas(b.ler('lufi0','2da'))[:3] if b.ler('lufi0','2da') else list(A.items())[:1])
sp=set(); falta=Counter()
def ab(t): return {r[0].lower():r for r in t if len(r)>1 and r[0]!='*'}
for k,t in A.items():
    if not t or not B.get(k): print('sem',k,bool(t)); continue
    x,y=ab(t),ab(B[k])
    for n,r in x.items():
        if n not in y: falta[n]+=1; print('FALTA',k,n)
        elif r[3:]!=y[n][3:]: print('regra',k,n,r,y[n]) if falta['r']<12 else 0; falta['r']+=1
        sp.add(n)
for n in sorted(sp):
    s=n[3:]
    if not b.ler(s,'spl'): print('orig sem',s); continue
    if not h.mesmos_numeros(b,s,f,s):
        p,q=h.numeros(b,s),h.numeros(f,s)
        print('DIFERE',s,len(p),len(q)); 
        for (c1,r1),(c2,r2) in list(zip(p,q))[:1]:
            print('   cab',c1,c2,'\n   so orig',sorted(map(str,r1-r2))[:5],'\n   so saga',sorted(map(str,r2-r1))[:5])
print(len(sp),'HLA')
for g in o:
    print(g,'druida:',h.poderes(o[g].ler('clabdr01','2da')))
print('saga druida:',h.poderes(f.ler('clabdr01','2da')))
