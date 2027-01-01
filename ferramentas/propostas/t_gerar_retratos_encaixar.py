from funcao import encaixar

class Img:
    def __init__(self, w, h):
        self.size = (w, h)
        self._crops = []
    def crop(self, box):
        self._crops.append(box)
        return Img(box[2] - box[0], box[3] - box[1])

# Caso comum: imagem larga (limitada pela altura)
img = Img(400, 300)
r = encaixar(img)
assert r.size == (191, 300), f"devolveu {r.size}, esperado (191, 300), porque alvo=round(300*210/330)=191, x=(400-191)//2=104, crop=(104,0,295,300)"

# Limite exato: w == round(h*210/330) -> alvo = w
img = Img(191, 300)
r = encaixar(img)
assert r.size == (191, 300), f"devolveu {r.size}, esperado (191, 300), porque alvo=min(191,191)=191"

# Um a menos: w < round(h*210/330) -> alvo = w (limitado pela largura)
img = Img(190, 300)
r = encaixar(img)
assert r.size == (190, 299), f"devolveu {r.size}, esperado (190, 299), porque alvo=190, altura=round(190*330/210)=299, min(300,299)=299"

# Um a mais: w > round(h*210/330) -> alvo = round(h*210/330) (limitado pela altura)
img = Img(192, 300)
r = encaixar(img)
assert r.size == (191, 300), f"devolveu {r.size}, esperado (191, 300), porque alvo=round(300*210/330)=191"

# Imagem alta/estreita: limitada pela largura, altura cortada
img = Img(200, 500)
r = encaixar(img)
assert r.size == (200, 314), f"devolveu {r.size}, esperado (200, 314), porque alvo=200, altura=round(200*330/210)=314, min(500,314)=314"

# Limite exato altura: h == round(alvo*330/210)
img = Img(210, 330)
r = encaixar(img)
assert r.size == (210, 330), f"devolveu {r.size}, esperado (210, 330), porque alvo=210, altura=round(210*330/210)=330, min(330,330)=330"

# Um a menos altura: h < round(alvo*330/210) -> altura = h
img = Img(210, 329)
r = encaixar(img)
assert r.size == (209, 328), f"devolveu {r.size}, esperado (209, 328), porque alvo=round(329*210/330)=209, altura=round(209*330/210)=328, min(329,328)=328"

# Um a mais altura: h > round(alvo*330/210) -> altura = round(alvo*330/210)
img = Img(210, 331)
r = encaixar(img)
assert r.size == (210, 330), f"devolveu {r.size}, esperado (210, 330), porque alvo=210, altura=round(210*330/210)=330, min(331,330)=330"

# Quadrado pequeno
img = Img(100, 100)
r = encaixar(img)
assert r.size == (64, 100), f"devolveu {r.size}, esperado (64, 100), porque alvo=round(100*210/330)=64, x=(100-64)//2=18, altura=round(64*330/210)=100, min(100,100)=100"

# 1x1 (menor possivel)
img = Img(1, 1)
r = encaixar(img)
assert r.size == (1, 1), f"devolveu {r.size}, esperado (1, 1), porque alvo=min(1,round(1*210/330)=1)=1, x=0, altura=round(1*330/210)=2, min(1,2)=1"

print("CERTO")
