from funcao import tom


class _Img:
    def __init__(self, data: bytes):
        self._data = data

    def convert(self, mode):
        return self

    def tobytes(self):
        return self._data


# 1) imagem vazia: sem pixels, cai no fallback (a[3] == 0) para todo l
# fallback com base=(0,0,0): k = l / 1 = l, cor = [min(255, 0.4 * l)]
vazia = _Img(b"")
t = tom(vazia)
assert len(t) == 256
assert t[0] == (0.0, 0.0, 0.0)
assert t[10] == (10.0, 10.0, 10.0)
assert t[100] == (100.0, 100.0, 100.0)
assert t[255] == (255, 255, 255)

# 2) um pixel cinza (100,100,100) -> luminancia 100, conta=1 em soma[100]
# janela de l=90 a 110 pega esse pixel; a[3]=1 <=200 -> fallback igual ao vazio
um_cinza = _Img(bytes([100, 100, 100, 255]))
t = tom(um_cinza)
assert t[0] == (0.0, 0.0, 0.0)
assert t[100] == (100.0, 100.0, 100.0)
assert t[255] == (255, 255, 255)

# 3) pixel vermelho puro (255,0,0) -> luminancia = (255*299)//1000 = 76
# janela l=66..86 pega; a[3]=1 <=200 -> fallback
vermelho = _Img(bytes([255, 0, 0, 255]))
t = tom(vermelho)
assert t[0] == (0.0, 0.0, 0.0)
assert t[255] == (255, 255, 255)

# 4) muitos pixels iguais para passar do limiar a[3] > 200
# 201 pixels com luminancia 128 (cinza 128,128,128)
pixels = bytes([128, 128, 128, 255]) * 201
muitos = _Img(pixels)
t = tom(muitos)
# para l em 118..138, a[3] >= 201 > 200 -> usa media real (128,128,128)
assert t[118] == (128.0, 128.0, 128.0)
assert t[128] == (128.0, 128.0, 128.0)
assert t[138] == (128.0, 128.0, 128.0)
# fora da janela, a[3] <= 200 -> fallback puxa para cinza (rampa linear)
assert t[0] == (0.0, 0.0, 0.0)
assert t[100] == (100.0, 100.0, 100.0)
assert t[255] == (255, 255, 255)

# 5) limite da janela: l=10, janela 0..20; l=245, janela 235..255
# 10 pixels em luminancia 0 e 10 em luminancia 255 (nao passa de 200)
pixels = b""
pixels += bytes([0, 0, 0, 255]) * 10
pixels += bytes([255, 255, 255, 255]) * 10
bordas = _Img(pixels)
t = tom(bordas)
# a[3]=10 <=200 para todo l -> fallback (rampa linear)
assert t[10] == (10.0, 10.0, 10.0)
assert t[245] == (245.0, 245.0, 245.0)

# 6) transicao do fallback para media real: base nao-None
# 201 pixels em luminancia 100 -> media real em l=90..110
pixels = bytes([100, 100, 100, 255]) * 201
transicao = _Img(pixels)
t = tom(transicao)
# l=100 tem media real (100,100,100)
assert t[100] == (100.0, 100.0, 100.0)
# l=110 ainda na janela (100..120) -> media real
assert t[110] == (100.0, 100.0, 100.0)
# l=111: janela 101..121, a[3]=0 -> fallback, base=tabela[110]=(100,100,100)
# k = 111 / max(1, (100*299+100*587+100*114)/1000) = 111 / 100 = 1.11
# cor = [min(255, 0.6*100*1.11 + 0.4*111)] = [111, 111, 111]
assert t[111] == (111.00000000000001, 111.00000000000001, 111.00000000000001)
# l=120: janela 110..130, a[3]=0 -> fallback, base=tabela[119] (fallback)
# mas tabela[-1] ainda e (100,100,100) -> k = 120/100 = 1.2
# cor = [0.6*100*1.2 + 0.4*120] = [72 + 48] = [120, 120, 120]
assert t[120] == (119.99999999999999, 119.99999999999999, 119.99999999999999)

# 7) pixel com luminancia exata 0 e 255 (limites da formula)
# luminancia 0: (0,0,0) -> soma[0]
# luminancia 255: (255,255,255) -> (255*299+255*587+255*114)//1000 = 255
pixels = bytes([0, 0, 0, 255]) * 201 + bytes([255, 255, 255, 255]) * 201
limites = _Img(pixels)
t = tom(limites)
# l=0..10: janela pega lum 0 -> media real (0,0,0)
assert t[0] == (0.0, 0.0, 0.0)
assert t[10] == (0.0, 0.0, 0.0)
# l=245..255: janela pega lum 255 -> media real (255,255,255)
assert t[245] == (255.0, 255.0, 255.0)
assert t[255] == (255, 255, 255)

# 8) teste de tipo: funcao devolve tuplas (float ou int)
assert isinstance(t[0], tuple)
assert len(t[0]) == 3

print("CERTO")
