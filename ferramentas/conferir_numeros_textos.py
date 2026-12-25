#!/usr/bin/env python3
"""conferir_numeros_textos.py - P138 e P108: os numeros dos textos em portugues (magias, itens, kits, classes) contra os do ingles (so le).

Ja desconta pes em metros, libras em quilos e numeros por extenso. Cada linha e SUSPEITA: o juiz e o dado do arquivo (ler_spl.py), porque mod muda texto de proposito.
Uso: python3 ferramentas/conferir_numeros_textos.py JOGO     linha: quem, numero do texto, so no ingles, so no portugues, trechos
"""
import collections
import re
import struct
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_feiticos as f, auditar_progressao as a
J=Path(sys.argv[1])
x=f.Feiticos(J); eb=(J/'lang/en_US/dialog.tlk').read_bytes(); n,o=struct.unpack_from('<II',eb,10)
def en(i):
    if not 0<=i<n: return ''
    A,l=struct.unpack_from('<II',eb,18+26*i+18); return eb[o+A:o+A+l].decode('utf8','replace')
PAL={'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'twelve':12,'twenty':20,'um':1,'uma':1,'dois':2,'duas':2,'três':3,'quatro':4,'cinco':5,'seis':6,'sete':7,'oito':8,'nove':9,'dez':10,'doze':12,'vinte':20}
def nums(s):
    s=re.sub(r'(\d)[.,](\d{3})\b',r'\1\2',s); s=re.sub(r'(\d+)\s*(?:st|nd|rd|th)\b',r'\1',s)
    c=collections.Counter(int(z) for z in re.findall(r'\d+',s))
    p=collections.Counter(PAL[w] for w in re.findall(r'[a-zê]+',s.lower()) if w in PAL and w not in('um','uma','one'))
    return c,p
meus=x.do_jogador(); vistos={}
def poe(i,quem):
    if i>0 and i not in vistos: vistos[i]=quem
for s in x.nomes():
    b=x.k.pega(s,a.SPL)
    if len(b)>=0x72: poe(struct.unpack_from('<i',b,0x50)[0],('magia*' if s in meus else 'magia ')+s)
for s in sorted({q for q,t in x.k.r if t==a.ITM}|{q[:-4] for q in x.k.ov if q.endswith('.ITM')}):
    b=x.k.pega(s,a.ITM)
    if len(b)>=0x72: poe(struct.unpack_from('<i',b,0x54)[0],'item '+s)
for k,d in x.kits(): poe(a.num(d['HELP']) or 0,'kit '+d['ROWNAME'])
t=x.tab('CLASTEXT')
for l,v in t.lin: poe(a.num(v[t.col.index('DESCSTR')]) or 0,'classe '+l)
ruins=[];iguais=sem=0
for i,q in vistos.items():
    e,p=en(i),x.texto(i) or ''
    if not e.strip() or not p.strip(): sem+=1; continue
    (ec,ep),(pc,pp)=nums(e),nums(p)
    tudoE,tudoP=ec+ep,pc+pp
    falta=ec-tudoP; sobra=pc-tudoE
    for d in (falta,sobra): d.pop(1,None); d.pop(0,None)
    for v in list(falta):   # pes -> metros, libras -> quilos
        for w in list(sobra):
            if v in falta and w in sobra and (abs(v*0.3048-w)<=max(1,v*0.04) or abs(v*0.4536-w)<=max(1,v*0.03)): falta.pop(v); sobra.pop(w)
    if falta or sobra: ruins.append((q,i,dict(falta),dict(sobra),re.sub(r'\s+',' ',''.join(l+' / ' for l in e.splitlines() if any(re.search(r'\b%d\b'%v,l) for v in falta)))[:150],re.sub(r'\s+',' ',''.join(l+' / ' for l in p.splitlines() if any(re.search(r'\b%d\b'%v,l) for v in sobra)))[:150]))
    else: iguais+=1
print(len(vistos),'textos;',iguais,'iguais;',sem,'sem ingles;',len(ruins),'diferentes')
c=collections.Counter(r[0].split()[0] for r in ruins); print(c)
for r in sorted(ruins): print(*r)
