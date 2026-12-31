"""medir_repetidos.py JOGO - P389, P390 e P392, rascunho do levantamento: quantos feiticos fazem a mesma coisa, quantos mexem em frio e magia, nomes repetidos e os que se chamam terremoto. So le.

LIMITE: "regra identica" compara os efeitos sem a aparencia, mas ainda NAO olha quem chama nem o projetil; as familias uvNNNN de centenas sao geradas pelos nossos componentes, uma por opcao."""
import sys
import collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import habilidades_originais as h
from lojas_itens import Leitor
from pathlib import Path
import struct
l=Leitor(Path(sys.argv[1]))
g=collections.defaultdict(list); frio=[];rm=[];nomes=collections.defaultdict(set);tot=0;vazias=0
for n in l.nomes('spl'):
    d=l.ler(n,'spl')
    if not d or len(d)<0x72: continue
    tot+=1
    try: m=h.magia(d)
    except Exception: continue
    fx=lambda es:tuple(sorted((e['op'],e['p1'],e['p2'],e['rec'],e['dur'],e['save'],str(e['dados'])) for e in es if e['op'] not in h.VISUAL))
    k=(fx(m['globais']),tuple((c['alvo'],c['alcance'],fx(e)) for _,c,e in m['niveis']))
    todos=[e for _,_,e in m['niveis'] for e in e]+m['globais']
    if not [e for e in todos if e['op'] not in h.VISUAL]: vazias+=1
    else: g[k].append(n)
    t=(l.txt(struct.unpack_from('<i',d,8)[0]) or '').strip().lower()
    if t: nomes[t].append(n) if isinstance(nomes[t],list) else nomes[t].add(n)
    if any(e['op'] in(28,) for e in todos): frio.append(n)
    if any(e['op']==166 for e in todos): rm.append(n)
r=[v for v in g.values() if len(v)>1]
print(tot,'feiticos; grupos com regra identica',len(r),'arquivos neles',sum(map(len,r)),'; sem efeito de regra',vazias)
print('mexem em resistencia ao frio',len(frio),'; a magia',len(rm))
q={t:v for t,v in nomes.items() if len(v)>1}; print('nomes repetidos',len(q),'arquivos',sum(map(len,q.values())))
print('terremoto',{t:sorted(v) for t,v in nomes.items() if 'terremoto' in t or 'tremor' in t})
for v in sorted(r,key=len,reverse=True)[:5]: print(len(v),v[:8])
