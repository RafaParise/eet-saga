#!/usr/bin/env python3
"""ler_spl.py - mostra os efeitos de um ou mais feiticos da versao final (so le). Uso: python3 ferramentas/ler_spl.py SPCL751A SPWI123"""
import struct,sys,subprocess
from pathlib import Path
J=Path.home()/"Jogos/EET-iwd/eet"
def ler(n):
    for p in (J/"override").iterdir():
        if p.name.lower()==n.lower()+".spl": return p.read_bytes()
    d=Path.home()/".cache/eet-ler-spl"; d.mkdir(exist_ok=True)
    subprocess.run([str(Path.home()/"Jogos/EET-iwd/eet/weidu"),"--game",str(Path.home()/"Jogos/EET-iwd/eet"),"--noautoupdate","--no-exit-pause","--use-lang","pt_BR","--biff-get",n+".spl","--out",str(d)],capture_output=True,cwd=d)
    p=next((x for x in d.iterdir() if x.name.lower()==n.lower()+".spl"),None); return p.read_bytes() if p else None
def ef(d,p):
    op,al,po,a,b,ti,re,du,p1,p2,res,mx,mn,sv,sb=struct.unpack_from("<HBBIIBBIBB8sIIII"[0:0]+"<HBBiiBBiBB8siiii",d,p)
    return f"op{op} alvo{al} p1={a} p2={b} t={ti} dur={du} prob={p2}-{p1} {res.rstrip(chr(0).encode()).decode('latin1')} save={sv:#x}/{sb} dados={mx}x{mn}"
for n in sys.argv[1:]:
    d=ler(n)
    if not d: print(n,"nao achei"); continue
    ho,hn,eo,_,gn=struct.unpack_from("<IHIHH",d,0x64)
    print("==",n,"niveis",hn)
    for i in range(gn): print("  g",ef(d,eo+48*i))
    for h in range(hn):
        b=ho+40*h; lv=struct.unpack_from("<H",d,b+0x10)[0]; c,f=struct.unpack_from("<HH",d,b+0x1e)
        print("  nivel",lv,"alvo",d[b+0xc],"alcance",struct.unpack_from("<H",d,b+0xe)[0],"proj",struct.unpack_from("<H",d,b+0x26)[0])
        for i in range(c): print("     ",ef(d,eo+48*(f+i)))
