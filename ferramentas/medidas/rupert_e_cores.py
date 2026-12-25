"""tinturas do Rupert (preco, efeito, som) e itens com cor propria ao vestir (P127 a P132). Medida de 24/12/2026, so le a copia ~/Jogos/_prova-iwd2ui. Rodar da raiz do projeto: python3 ferramentas/medidas/rupert_e_cores.py"""
import sys,os,struct
from collections import Counter
sys.path.insert(0,'ferramentas')
import gerar_aparencias as g
f=g.Fonte(os.path.expanduser('~/Jogos/_prova-iwd2ui')); k=f.k
nomes={n for n,t in k.r if t==0x3ED}|{n[:-4] for n in k.ov if n.endswith('.ITM')}
r=[n for n in nomes if n.startswith('JL#')]; pr=Counter(); op=Counter(); snd=Counter()
for n in r:
    d=k.pega(n,0x3ED); pr[struct.unpack_from('<I',d,0x34)[0]]+=1
    ho,hn,eo=struct.unpack_from('<IHI',d,0x64)
    for e in range((len(d)-eo)//48):
        x=struct.unpack_from('<H',d,eo+48*e)[0]; dur=d[eo+48*e+12]; op[(x,'tempo',dur)]+=1
        if x==174: snd[d[eo+48*e+20:eo+48*e+28].split(b'\0')[0].decode()]+=1
print(len(r),'itens JL#; precos',pr.most_common(8)); print('efeitos',op.most_common(12)); print('sons',snd)
# itens do jogo que trazem cor propria ao vestir (efeito 7, tempo 2) e em quais lugares
c=Counter(); q=Counter()
for n in nomes:
    d=k.pega(n,0x3ED)
    if len(d)<0x72 or not struct.unpack_from('<I',d,0x18)[0]&4: continue
    eo,ei,en=struct.unpack_from('<IHH',d,0x6A); L=[struct.unpack_from('<II',d,eo+48*(ei+i)+4)[1] for i in range(en) if struct.unpack_from('<H',d,eo+48*(ei+i))[0]==7]
    t=struct.unpack_from('<H',d,0x1C)[0]
    if L: q[t]+=1; c.update(L)
print('com cor ao vestir',sum(q.values()),q.most_common(12)); print('lugares',{hex(a):b for a,b in c.most_common(20)})
