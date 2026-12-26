"""missoes_sem_lugar.py - P184: as missoes que o missoes.py nao soube por no guia, com a conversa ou roteiro que as poe no diario e quem cita a criatura (* = conversa de recrutavel). So le.
Uso: python3 ferramentas/missoes_sem_lugar.py JOGO   (~10 s, da raiz do projeto)"""
import sys,re,struct,collections,json
from pathlib import Path
sys.path.insert(0,"ferramentas")
import missoes as M
from lojas_itens import Leitor,res
l=Leitor(Path(sys.argv[1]))
linhas,sem,m=M.levantar(l)
de={e:q for q in sem for e in m[q]}
nomes={x:set(l.nomes(x)) for x in ("cre","bcs","dlg","are")}
dlgtxt={n:l.ler(n,"dlg") for n in nomes["dlg"]}
quem=collections.defaultdict(set)
for n,d in dlgtxt.items():
    for j in M.entradas_dlg(d):
        if j in de: quem[de[j]].add(("dlg",n))
for n in nomes["bcs"]:
    for j in M.entradas_bcs(l.ler(n,"bcs").decode("latin-1")):
        if j in de: quem[de[j]].add(("bcs",n))
pd=l.ler("pdialog","2da").decode("latin-1").lower(); idd=l.ler("interdia","2da").decode("latin-1").lower()
eq=set(re.findall(r"\S+",pd))|set(re.findall(r"\S+",idd))
# quem cita
cit=collections.defaultdict(set)
for n,d in dlgtxt.items():
    for c in {x.lower() for x in M.RE_CRIA.findall(M.textos_dlg(d))}: cit[c].add("dlg:"+n)
for n in nomes["bcs"]:
    for c in {x.lower() for x in M.RE_CRIA.findall(l.ler(n,"bcs").decode("latin-1"))}: cit[c].add("bcs:"+n)
falam=collections.defaultdict(set)
for c in nomes["cre"]:
    d=l.ler(c,"cre")
    if d[:8]==b"CRE V1.0":
        falam[res(d[0x2CC:0x2D4])].add(c)
for q in sem:
    fs=sorted(quem[q])
    eqp=any(k=="dlg" and n in eq for k,n in fs)
    det=[]
    for k,n in fs[:3]:
        cs=falam.get(n,()) if k=="dlg" else ()
        det.append(f"{k}:{n}{'*' if n in eq else ''}<-{sorted(cs)[:3]}<-{sorted(set().union(*[cit[c] for c in cs]) | cit[n])[:4]}")
    print(q,"|",l.txt(q)[:45],"|",len(m[q]),"|",det if fs else "NINGUEM")
