"""so leitura: a ordem corrigir_textos -> traduzir_local deixa texto do IWD2 em ingles? refaz as duas ordens em memoria, a partir do dialog.tlk guardado antes da traducao"""
import sys, json, time
from pathlib import Path
R=Path('~/Projetos/Enhanced Edition Trilogy (EET)'); sys.path.insert(0,str(R/'ferramentas'))
import traduzir_local as T, corrigir_textos as K, consertar_tlk_eet as C
t0=time.time(); J=Path.home()/'Jogos'; Z=J/'_prova-zero'
cache=T.completar(T.ler_cache()); curto=json.loads(T.NOMES.read_text(encoding='utf-8'))['nomes']
antes=C.ler(Z/'lang/pt_BR/dialog.tlk.antes-traduzir-tlk')[1]; z=T.ler(Z)[1]; l=T.ler(J/'_prova-leva21')[1]
f=T.faltam_no_jogo(Z,z,cache); print('faltam',len(f),'tamanhos',len(antes),len(z),len(l))
idx=sorted({i[0] if isinstance(i,tuple) else i for i in f})
lst=K.nomes()
def nom(es): return K.corrigir_nomes(es,lst)[0]
def loc(es):
    o=[]
    for c,b in es:
        t=b.decode('utf-8','replace'); s=t.strip()
        if s in curto: t=t.replace(s,curto[s])
        n=T.montar(t,cache); o.append((c,(t if n is None else n).encode()))
    return o

F=json.load(open('textos-da-ordem.json')); base=[antes[i] for i in F]
c=nom(loc(nom(base)))
print('ordem de hoje + 2a passada do corretor = zero:',sum(x[1]==z[i][1] for x,i in zip(c,F)),'de',len(F))
D=[i for i in T.FAIXA if i<min(len(z),len(l)) and z[i][1]!=l[i][1]]
ing=[i for i in D if T.ingles(z[i][1].decode()) and not T.ingles(l[i][1].decode())]
print('faixa: zero != leva21',len(D),'; em ingles so na zero',len(ing)); json.dump(D,open('zero-dif-l21.json','w'))
for i in [x for x in D if x not in set(idx)][:25]: print(i,repr(z[i][1].decode()[:75]),'|',repr(l[i][1].decode()[:75]))
