#!/usr/bin/env python3
"""contar_poderes.py - P65: conta os poderes de kit (SPCL...) das fichas UVT em cada save de uma prova. So le. Uso: python3 ferramentas/contar_poderes.py ~/.cache/eet-final/unidas"""
import sys
from pathlib import Path
import provar_volta as v, classe_dupla as k, comparar_personagem as c
from collections import Counter
d=Path(sys.argv[1])
for q in ('antes','subiu','depois','fora','volta'):
    s=v.ultimo(d/'partida'/q)
    if not s: continue
    g=v.gam_de(s).read_bytes()
    for _,co,ct in k.registros(g):
        x=c.ler_cre(g[co:co+ct])
        if x['interno'].startswith(v.MARCA):
            print(q,x['interno'],x['niveis'],{a:b for a,b in x['memo'].items() if a.startswith('SPCL')}, {a:b for a,b in x['efeitos'].items() if 'SPCL' in str(a)})
