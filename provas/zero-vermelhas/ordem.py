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
ok=[i for i in idx if i<len(antes)]; base=[antes[i] for i in ok]
a=loc(nom(base)); b=nom(loc(base))
print('no backup:',len(ok),'de',len(idx))
print('ordem de hoje reproduz a zero:',sum(x[1]==z[i][1] for x,i in zip(a,ok)))
print('ordem trocada sai do ingles:',sum(x[1]!=y[1] for x,y in zip(a,b)),'igual a leva21:',sum(x[1]==l[i][1] for x,i in zip(b,ok)))
for i,o,x,y in zip(ok,base,a,b):
    if x[1]!=z[i][1] or y[1]!=l[i][1]: print(i,'\n  ORIG',o[1][:110],'\n  HOJE',x[1][:110],'\n  ZERO',z[i][1][:110],'\n  TROCA',y[1].decode()[:110],'\n  L21',l[i][1].decode()[:110])
for i in (226705,226706): print(i,[e[i][1].decode()[:60] if i<len(e) else None for e in (antes,z,l)])
print('segundos',round(time.time()-t0))
