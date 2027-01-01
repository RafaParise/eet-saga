"""so leitura: qual historia nova falta na zero, e como esta o mesmo numero na leva 21"""
import sys, json, difflib
from pathlib import Path
E=Path.home()/'Projetos/univo-core/entregas-eet'; sys.path.insert(0,str(E))
import gerar_itens_iwd2 as g
J=Path.home()/'Jogos'; r=g.regras(json.loads(g.TROCAS.read_text(encoding='utf-8')))
z,l=(g.ler_tlk(J/c/g.IDIOMA[0]) for c in ('_prova-zero','_prova-leva21'))
tz={g.partir(x)[0] for x in z}
for h,(n,_) in r.items():
    if n in tz: continue
    ids=[i for i,x in enumerate(l) if g.partir(x)[0]==n]
    print('falta; na leva21 em',ids[:8],'velha na zero:',h in tz)
    perto=[i for i,x in enumerate(z) if x[:25]==n[:25]] or [i for i,x in enumerate(z) if len(x)>80 and n[40:80] in x]
    print('na zero, perto:',perto[:8])
    for i in perto[:2]:
        a=g.partir(z[i])[0]
        for t,a0,a1,b0,b1 in difflib.SequenceMatcher(None,n,a,autojunk=False).get_opcodes():
            if t!='equal': print(i,t,repr(n[max(0,a0-25):a1+25]),'>',repr(a[max(0,b0-25):b1+25]))
