import sys
from pathlib import Path
R=Path('~/Projetos/Enhanced Edition Trilogy (EET)'); E=Path.home()/'Projetos/univo-core/entregas-eet'
sys.path[:0]=[str(E),str(R/'ferramentas')]
import corrigir_textos as K, gerar_itens_iwd2 as g, inspect
J=Path.home()/'Jogos'; z,l=(g.ler_tlk(J/c/g.IDIOMA[0]) for c in ('_prova-zero','_prova-leva21'))
print(inspect.getsource(K.corrigir)); print(inspect.getsource(K.trocas))
for i in (294387,298963):
    r=K.corrigir([(b'',l[i].encode())],K.trocas()); e=r[0] if isinstance(r,tuple) else r
    n=e[0][1].decode(); print(i,'leva21 + trocas == zero:',n==z[i])
    if n!=z[i]: print(repr(n[:200])); print(repr(z[i][:200]))
