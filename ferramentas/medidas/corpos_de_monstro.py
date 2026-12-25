"""ogro, orc, goblin e parecidos: tipo do corpo, altura de armas e tinta (P133, P134). Medida de 24/12/2026, so le a copia ~/Jogos/_prova-iwd2ui. Rodar da raiz do projeto: python3 ferramentas/medidas/corpos_de_monstro.py"""
import sys,os,re
sys.path.insert(0,'ferramentas')
import gerar_aparencias as g
f=g.Fonte(os.path.expanduser('~/Jogos/_prova-iwd2ui')); k=f.k
bams={n for n,t in k.r if t==g.BAM}|{n[:-4] for n in k.ov if n.endswith('.BAM')}
for l in k.pega('ANIMATE',0x3F0).decode('latin1').splitlines():
    m=re.match(r'\s*(0x[0-9A-Fa-f]+)\s+(\S+)',l)
    if m and re.search(r'OGRE|ORC(?!H)|GOBLIN|KOBOLD|GNOLL|BUGBEAR|HOBGOB|OGRILLON|HALF_?OGRE',m[2].upper()):
        n=int(m[1],16); i=f.ini(n)
        if not i: print(m[1],m[2],'sem ini'); continue
        rr=g.valor(i,'resref'); a=[b for b in bams if rr and b.startswith(rr)]
        print(m[1],m[2],'tipo',g.valor(i,'animation_type'),'corpo',rr,'arquivos',len(a),'altura de armas',g.valor(i,'height_code') or '-','tinta',g.valor(i,'false_color') or '-')
