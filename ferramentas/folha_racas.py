"""folha_racas.py SAIDA.png - junta numa folha as fotos de prova_criacao_iwd2.sh racaR-1 (as nove racas novas)."""
from PIL import Image, ImageDraw
from pathlib import Path
import sys
h=Path.home()/"Jogos/_fotos-provas"; n="orc goblin hobgoblin kobold gnoll bugbear meio-ogro ogro ogro_mago".split()
o=Image.new("RGB",(3*640,9*0+3*3*0+3*620),"black"); d=ImageDraw.Draw(o)
for i,x in enumerate(n):
    p=h/f"raca{8+i}-1"; X,Y=i%3*640,i//3*620
    for j,(f,c,w) in enumerate((("raca",(210,60,1130,640),320),("janela",(140,0,1140,700),320),("jogo",(400,100,900,440),320),("ficha",(140,0,1140,560),320))):
        if (p/f"{f}.png").is_file():
            a=Image.open(p/f"{f}.png").convert("RGB").crop(c); a=a.resize((w,a.height*w//a.width)); o.paste(a,(X+j%2*320,Y+20+j//2*230))
    d.text((X+4,Y+4),x,fill="yellow")
o.save(sys.argv[1])
