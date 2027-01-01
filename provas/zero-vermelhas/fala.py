"""so leitura: 60ytarch na zero e na leva 21, respostas 0 a 12"""
import sys
from pathlib import Path
E=Path.home()/'Projetos/univo-core/entregas-eet'; sys.path.insert(0,str(E))
import gerar_fala_uma_vez as f, hashlib
import missoes as m
J=Path.home()/'Jogos'
for c in ('_prova-zero','_prova-leva21'):
    l=m.Leitor(J/c); b=l.ler('60ytarch','dlg'); d=f.g.ler(b)
    print('##',c,len(b),hashlib.sha256(b).hexdigest()[:12],'estados',len(d['estados']),'respostas',len(d['respostas']))
    for i,e in enumerate(d['estados'][:8]): print(' E',i,e, repr(l.txt(e[0]))[:110])
    for i,x in enumerate(d['respostas'][:12]): print(' R',i,{k:(v if not isinstance(v,(str,bytes)) else v[:260]) for k,v in x.items()})
