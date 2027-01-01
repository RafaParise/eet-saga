"""prova_da_prova.py LISTA - LISTA tem um caminho de prova proposta por linha. Cada uma: passa na funcao de hoje? reprova quando ela devolve None ou vazio? Prova que passa com a funcao quebrada nao prova nada.
Rodar em ferramentas/. Linha boa: hoje=True, passa_com_None=False, passa_com_vazio=False."""
import sys,types,subprocess,importlib
from pathlib import Path
A=Path('.').resolve();sys.path.insert(0,str(A))
if len(sys.argv)==3:
    import test_propostas as tp
    arq=Path(sys.argv[2]);mod,f=tp.alvo(arq.stem)
    if not mod: print(arq.stem,'SEM ALVO');sys.exit()
    def roda(troca):
        m=types.ModuleType('funcao');m.__dict__.update({k:v for k,v in vars(mod).items() if not k.startswith('__')})
        n=[0];orig=getattr(mod,f)
        def g(*a,**k):
            n[0]+=1;return troca(orig,a,k)
        setattr(m,f,g);sys.modules['funcao']=m
        try: exec(compile(arq.read_text(),str(arq),'exec'),{'__name__':'__main__','__file__':str(arq)});return True,n[0]
        except BaseException as e: return False,n[0]
    if not callable(getattr(mod,f)): print(arq.stem,'NAO E FUNCAO');sys.exit()
    def vazio(o,a,k):
        r=o(*a,**k)
        try:return type(r)()
        except Exception:return None
    b=roda(lambda o,a,k:o(*a,**k));r=[roda(t)[0] for t in (lambda o,a,k:None,vazio)]
    print(arq.stem,f'hoje={b[0]} chamadas={b[1]} passa_com_None={r[0]} passa_com_vazio={r[1]}')
else:
    from concurrent.futures import ThreadPoolExecutor
    L=[x.strip() for x in open(sys.argv[1])]
    with ThreadPoolExecutor(3) as ex:
        for s in ex.map(lambda x:subprocess.run([sys.executable,__file__,'um',x],capture_output=True,text=True,timeout=60,stdin=subprocess.DEVNULL),L): print((s.stdout.strip().splitlines() or ['CAIU '+s.stderr[-150:]])[-1])
