"""chave_jogo.py - le qualquer recurso do jogo: K(pasta).ler(NOME, TIPO) do chitin.key; .pega() olha o override antes."""
import struct,sys,re
from pathlib import Path
class K:
    def __init__(s,j):
        s.j=Path(j);b=(s.j/'chitin.key').read_bytes()
        nb,nr,ob,orr=struct.unpack_from('<IIII',b,8);s.bif=[]
        for i in range(nb):
            l,o,n,f=struct.unpack_from('<IIHH',b,ob+12*i);s.bif.append(b[o:o+n].rstrip(b'\0').decode('latin1').replace('\\','/'))
        s.r={}
        for i in range(nr):
            n,t,l=struct.unpack_from('<8sHI',b,orr+14*i);s.r[(n.rstrip(b'\0').decode('latin1').upper(),t)]=l
    def ler(s,n,t):
        l=s.r[(n.upper(),t)];p=s.bif[l>>20]
        q=s.j/p
        if not q.exists():
            q=s.j
            for parte in p.split('/'): q=next(x for x in q.iterdir() if x.name.lower()==parte.lower())
        with open(q,'rb') as f:
            h=f.read(20);nf,nt,o=struct.unpack_from('<III',h,8);f.seek(o);T=f.read(16*nf)
            for i in range(nf):
                loc,of,sz,ty=struct.unpack_from('<IIIH',T,16*i)
                if loc&0x3fff==l&0x3fff: f.seek(of);return f.read(sz)

    EXT={0x3F8: 'eff', 0x3FD: 'pro', 1:'bmp',1000:'bam',0x3ed:'itm',0x3ee:'spl',0x3f0:'ids',0x3f1:'cre',0x3f3:'dlg',0x3f4:'2da',0x802:'ini'}
    def pega(s,n,t):
        if not hasattr(s,'ov'): s.ov={p.name.upper():p for p in (s.j/'override').iterdir()}
        p=s.ov.get(f'{n}.{s.EXT[t]}'.upper())
        return p.read_bytes() if p else s.ler(n,t)
