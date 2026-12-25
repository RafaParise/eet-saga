"""elmos, escudos, armaduras e as bolsas: codigo de boneco, icone, nome e texto (P121 a P124). Medida de 24/12/2026, so le a copia ~/Jogos/_prova-iwd2ui. Rodar da raiz do projeto: python3 ferramentas/medidas/itens_vestidos.py"""
import sys,os,struct,re
from collections import defaultdict
sys.path.insert(0,'ferramentas')
import gerar_aparencias as g
J=os.path.expanduser('~/Jogos/_prova-iwd2ui'); f=g.Fonte(J); k=f.k
b=open(J+'/lang/pt_BR/dialog.tlk','rb').read(); n,o=struct.unpack_from('<II',b,10)
def s(i):
    if i>=n: return ''
    p,l=struct.unpack_from('<II',b,18+26*i+18); return b[o+p:o+p+l].decode('utf8','replace')
nomes={n for n,t in k.r if t==0x3ED}|{n[:-4] for n in k.ov if n.endswith('.ITM')}
grp=defaultdict(lambda:defaultdict(set)); cont=[]
for i in sorted(nomes):
    d=k.pega(i,0x3ED)
    if len(d)<0x72: continue
    t=struct.unpack_from('<H',d,0x1C)[0]; fl=struct.unpack_from('<I',d,0x18)[0]
    a=d[0x22:0x24].decode('latin1').strip('\0 '); ic=d[0x3A:0x42].split(b'\0')[0].decode('latin1').upper()
    x=struct.unpack_from('<II',d,0x08); nome=s(x[1]) or s(x[0]); desc=s(struct.unpack_from('<I',d,0x54)[0]) or s(struct.unpack_from('<I',d,0x50)[0])
    if fl&4 and ic and t in (2,7,12,41,47,49,53,60,61,62,63,64,65,66,67,68): grp[t][a].add(ic)
    if t in (36,58): cont.append((i,nome,ic,d[0x1E:0x22].hex(),struct.unpack_from('<I',d,0x4C)[0]))
    if t in (7,12,41,47,49,53) and re.search(r'canec|pav[êe]s|tankard|gigante',(nome+desc).lower()): print(i,'tipo',t,'boneco',a,'icone',ic,'|',nome,'|',re.sub(r'\s+',' ',desc)[:230])
for t,v in sorted(grp.items()): print('TIPO',t,{a:len(c) for a,c in sorted(v.items())})
print('RECIPIENTES',len(cont)); [print(*c) for c in cont]
