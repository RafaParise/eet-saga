#!/usr/bin/env python3
"""animacoes_iwd2.py PNG - P106: mede as 78 peças (BAM) da interface do IWD2 comprado, onde os menus dele (CHU) as usam e se o jogo da saga tem o mesmo nome;
desenha numa folha as que têm 5 quadros ou mais por ciclo. De qualquer pasta. Só lê; o PNG é arte comprada: fora do git."""
import os,sys,collections,struct
from pathlib import Path
if len(sys.argv)!=2: sys.exit(__doc__)
sys.argv[1]=str(Path(sys.argv[1]).resolve()); os.chdir(Path.home()/"Projetos-locais/Enhanced Edition Trilogy (EET)")
sys.path.insert(0,"ferramentas"); sys.dont_write_bytecode=True
import telas_iwd2 as t
from PIL import Image,ImageDraw
from pathlib import Path
j=t.Jogo(); uso=collections.defaultdict(set)
for n in j.nomes("CHU"):
    try: ws=t.chu(j.ler(n,"CHU"))
    except (struct.error,ValueError) as e: print("CHU ruim",n,e); continue
    for w in ws:
        for c in w["controles"]:
            if c.get("bam"): uso[c["bam"]].add((n,w["id"],c["tipo"],c["ciclo"]))
g=sorted(n for (n,ty),l in j.recursos.items() if ty==0x3E8 and "guibam" in j.bifs[l>>20].lower())
from chave_jogo import K
saga=K(Path.home()/"Jogos/_prova-iwd2ui"); 
tem={n for n,ty in saga.r if ty==1000}|{p.stem.upper() for p in (saga.j/"override").iterdir() if p.suffix.lower()==".bam"}
im=Image.new("RGB",(2000,3000),(70,70,70)); d=ImageDraw.Draw(im); y=0
for n in g:
    b=t.Bam(j.ler(n,"BAM")); cs=[len(c) for c in b.ciclos]
    print(n,"q",len(b.quadros),"c",cs[:14],max((q[0],q[1]) for q in b.quadros),"CHU",len(uso[n]),*[f"{a}/{w}:{k}" for a,w,k in sorted({(a,w,k) for a,w,k,_ in uso[n]})[:2]],"saga" if n in tem else "-")
    if max(cs)>4 and y<2900:
        d.text((0,y),n,fill="white"); x=0; h=0; y+=11
        for c in b.ciclos[:3]:
            for q in c[:40]:
                if q>=len(b.quadros): continue
                f=b.quadro(q); f.thumbnail((90,90))
                if x+f.width>2000: break
                im.paste(f,(x,y),f); x+=f.width+2; h=max(h,f.height)
        y+=h+3
im.crop((0,0,2000,min(y,3000))).save(sys.argv[1]); print(y)
