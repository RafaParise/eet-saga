#!/usr/bin/env python3
"""poderes_sem_feitico.py [JOGO] - P315: quantos feiticos e poderes usados por criatura (ficha ou roteiro) estao sem nome, descricao ou icone, por tipo; e os do Baeloth (so le, ~1 min).

Limites: o roteiro e lido por nome entre aspas e por numero do spell.ids (pode contar numero que nao e magia); poder que vem de item ou de efeito aplicado por outro feitico ainda nao entra."""
import sys,struct,os,re,collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lojas_itens import Leitor,res
l=Leitor(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Jogos/_prova-final-r"))
S={}
for n in l.nomes("spl"):
    d=l.ler(n,"spl")
    if d[:4]!=b"SPL " or len(d)<0x72: continue
    t=lambda p:(l.txt(struct.unpack_from("<i",d,p)[0]) or "").strip()
    S[n]=(struct.unpack_from("<H",d,0x1C)[0],struct.unpack_from("<I",d,0x34)[0],t(8),t(0x50),res(d[0x3A:0x42]))
usa=collections.defaultdict(set); bael={}
asp=re.compile(rb'"([A-Za-z0-9_#\-!~\']{2,8})"')
ids={}
for x in l.ler("spell","ids").decode("latin1").splitlines():
    p=x.split()
    if len(p)>1 and p[0].isdigit():
        k=int(p[0]); pre={1:"sppr",2:"spwi",3:"spin",4:"spcl"}.get(k//1000)
        if pre: ids[k]=f"{pre}{k%1000:03d}"
bcs={}
def rot(b):
    if b not in bcs:
        d=l.ler(b,"bcs"); f={x.decode("latin1").lower() for x in asp.findall(d)}&set(S)
        # acoes de lancar: numero do spell.ids solto no roteiro
        f|={ids[int(k)] for k in re.findall(rb"(?<![\d-])([1-4]\d{3})(?!\d)",d) if int(k) in ids and ids[int(k)] in S} if re.search(rb"AC\n",d) else set()
        bcs[b]=f
    return bcs[b]
for c in l.nomes("cre"):
    d=l.ler(c,"cre")
    if d[:8]!=b"CRE V1.0": continue
    o,q=struct.unpack_from("<II",d,0x2A0); f={res(d[o+12*k:o+12*k+8]) for k in range(q)}
    g=set()
    for p in range(0x248,0x270,8):
        b=res(d[p:p+8])
        if b: g|=rot(b)
    for s in (f|g)&set(S): usa[s].add(c)
    nome=l.txt(struct.unpack_from("<i",d,8)[0]) or ""
    if "aeloth" in nome or "baelo" in c: bael[c]=(nome,sorted(f&set(S)),sorted((g-f)&set(S)))
T={1:"mago",2:"sacerdote",4:"nata/especial",0:"especial",3:"psionico",5:"bardo"}
def linha(nome,v):
    print(f"{nome:44}{len(v):6}  sem nome {sum(not S[s][2] for s in v):5}  sem descricao {sum(len(S[s][3])<40 for s in v):5}  sem icone {sum(not S[s][4] for s in v):5}")
linha("todos os .spl",list(S)); linha("usados por criatura (ficha ou roteiro)",list(usa))
for t in sorted({v[0] for v in S.values()}): linha("  usados, tipo "+T.get(t,str(t)),[s for s in usa if S[s][0]==t])
for c,(n,f,g) in bael.items():
    x=[s for s in f+g if len(S[s][3])<40 or not S[s][2]]
    print(c,n,"ficha",len(f),"roteiro",len(g),"incompletos:",[(s,S[s][2][:26]) for s in x][:14])
