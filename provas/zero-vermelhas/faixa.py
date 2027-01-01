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

F=[i for i in T.FAIXA if i<len(antes) and antes[i][1]!=z[i][1]]
base=[antes[i] for i in F]; a=loc(nom(base)); b=nom(loc(base))
d=[i for i,x,y in zip(F,a,b) if x[1]!=y[1]]
B=dict(zip(F,b))
print('faixa mudada',len(F),'textos que a ordem muda',len(d),'desses a zero difere da leva21',sum(z[i][1]!=l[i][1] for i in d),'e a ordem trocada da o texto da leva21',sum(B[i][1]==l[i][1] for i in d))
json.dump(d,open('textos-da-ordem.json','w'))
for i in d:
    if B[i][1]!=l[i][1]: print(i,repr(z[i][1].decode()[:80]),'|',repr(B[i][1].decode()[:80]),'|',repr(l[i][1].decode()[:80]))
for i in (297948,297991,298921,299165,299292,299478,298528,299090,299083,298042): print(i,i in d,repr(antes[i][1].decode()[:50]),repr(z[i][1].decode()[:50]),repr(l[i][1].decode()[:50]))
