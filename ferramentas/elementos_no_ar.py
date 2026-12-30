"""elementos_no_ar.py - P346: quais armas e municoes levam dano de elemento de longe, por projetil, e se o numero dele e citado por imunidade (so le, _prova-classes). Rodar da raiz do projeto."""
import sys
sys.path.insert(0,'ferramentas')
from desenhos_do_iwd import numeros,campo,texto
from lojas_itens import Leitor
l=Leitor('~/Jogos/_prova-classes'); n=numeros(l)
for k in (3,4,7,14,18,20,25,32,35,37,38,40,68,96,103,105,108,109,188,191,193,207):
    x=n.get(k-1,''); p=l.ler(x,'pro') if x else b''
    print(k,x,len(p),campo(p,'<H',8) if len(p)>0x10 else '-',texto(p,0x104) if len(p)>=0x200 else '-')
print(max(n), [x for x in n.values() if x.startswith('uvel')])
print('====')
import struct,collections
from desenhos_do_iwd import citados,ler
c=citados(l)
ARMA={5,14,15,16,17,18,19,20,21,22,23,24,25,26,27,29,30,31,57,69}
D={1:'acido',2:'frio',4:'raio',8:'fogo',32:'veneno',64:'magia'}
u=collections.defaultdict(set); it=collections.defaultdict(list); quem=collections.defaultdict(set)
for i in sorted(l.nomes('itm')):
    d=l.ler(i,'itm')
    if len(d)<0x72: continue
    t=campo(d,'<H',0x1c); fx=campo(d,'<I',0x6a)
    for h in ler(d,56)[1]:
        p=campo(h,'<H',0x2a)-1
        if h[0]!=2 or p<1: continue
        nf,fi=campo(h,'<H',0x1e),campo(h,'<H',0x20); el=collections.Counter()
        for k in range(fi,fi+nf):
            e=fx+48*k
            if campo(d,'<H',e)==12 and (x:=campo(d,'<I',e+8)>>16) in D: el[D[x]]+=campo(d,'<i',e+4)+campo(d,'<I',e+0x1c)*(campo(d,'<I',e+0x20)+1)/2
        a=el.most_common(1)[0][0] if el and t in ARMA else '-'
        u[p].add(a)
        if a!='-': it[p,a].append(i)
for i in l.nomes('spl'):
    d=l.ler(i,'spl')
    if len(d)<0x72: continue
    o,q=campo(d,'<I',0x64),campo(d,'<H',0x68)
    for k in range(q):
        if o+40*k+40<=len(d): u[campo(d,'<H',o+40*k+0x26)-1].add('magia-spl')
r=collections.Counter()
for (p,a),v in sorted(it.items()):
    so=u[p]=={a}; k=('direto' if so else 'clonar',('citado' if p in c else 'livre')); r[k]+=1
    if not so: print(p,n.get(p),a,k[1],len(v),v[:3],'com',u[p]-{a})
print(r, 'itens',sum(map(len,it.values())),'citados',len(c))
