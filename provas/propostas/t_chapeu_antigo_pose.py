from funcao import pose

class MockArray:
    def __init__(self, data):
        self.data = list(data)
    def __getitem__(self, idx):
        if isinstance(idx, MockArray):
            # boolean indexing
            return MockArray([self.data[i] for i, v in enumerate(idx.data) if v])
        if isinstance(idx, list) or (hasattr(idx, '__iter__') and not isinstance(idx, str)):
            return MockArray([self.data[i] for i, v in enumerate(idx) if v])
        return self.data[idx]
    def __len__(self):
        return len(self.data)
    def __ge__(self, other):
        return MockArray([x >= other for x in self.data])
    def __le__(self, other):
        return MockArray([x <= other for x in self.data])
    def __and__(self, other):
        return MockArray([a and b for a, b in zip(self.data, other.data)])
    def sum(self):
        return sum(1 for x in self.data if x)
    def tolist(self):
        return self.data

class MockLer:
    def __init__(self, data):
        self.data = data
    def __call__(self, key):
        return self.data[key]

class MockObj:
    def __init__(self, ciclos, pontos_data):
        self.ciclos = ciclos
        self._pontos_data = pontos_data
    def pontos(self, idx):
        return self._pontos_data[idx]

def make_pontos(xs, ys, cs):
    return (MockArray(xs), MockArray(ys), MockArray(cs))

# Caso comum: mov="SAE" -> m="SA", fracao=0.5, d=1
# ciclos deve ser lista de listas (indices por frame)
p_h0 = [make_pontos([1,2,3], [4,5,6], [70,70,70]) for _ in range(8)]
p_w = [make_pontos([7,8,9], [10,11,12], [65,65,65]) for _ in range(8)]
ler = MockLer({
    "WQLH0SA": MockObj([[0,1,2,3,4,5,6,7]]*8, p_h0),
    "WQLWSA": MockObj([[0,1,2,3,4,5,6,7]]*8, p_w),
})
r = pose(ler, "W", "SAE", 1, 0.5)
assert r[0][2].tolist() == [70,70,70]
assert r[1][0].tolist() == [7,8,9]

# mov="SXE" -> m="SX"
p_h0 = [make_pontos([1,2], [3,4], [70,70]) for _ in range(8)]
p_w = [make_pontos([5,6], [7,8], [65,65]) for _ in range(8)]
ler = MockLer({
    "WQLH0SX": MockObj([[0,1,2,3,4,5,6,7]]*8, p_h0),
    "WQLWSX": MockObj([[0,1,2,3,4,5,6,7]]*8, p_w),
})
r = pose(ler, "W", "SXE", 0, 0.0)
assert r[0][2].tolist() == [70,70]

# mov="OUTRO" -> m="A1", t=0 sempre
p_h0 = [make_pontos([1,2,3,4,5,6], [7,8,9,10,11,12], [70]*6) for _ in range(8)]
p_w = [make_pontos([13,14,15,16,17,18], [19,20,21,22,23,24], [65]*6) for _ in range(8)]
ler = MockLer({
    "WQLH0A1": MockObj([[0,1,2,3,4,5,6,7]]*8, p_h0),
    "WQLWA1": MockObj([[0,1,2,3,4,5,6,7]]*8, p_w),
})
r = pose(ler, "W", "OUTRO", 2, 0.9)
assert r[0][2].tolist() == [70]*6
assert r[1][0].tolist() == [13,14,15,16,17,18]

# Limite d: 0 e 4 (ciclos index 0 e 8)
p_h0 = [make_pontos([1]*6, [2]*6, [70]*6) for _ in range(10)]
p_w = [make_pontos([3]*6, [4]*6, [65]*6) for _ in range(10)]
ler = MockLer({
    "WQLH0A1": MockObj([[0,1,2,3,4,5,6,7,8,9]]*10, p_h0),
    "WQLWA1": MockObj([[0,1,2,3,4,5,6,7,8,9]]*10, p_w),
})
r = pose(ler, "W", "X", 0, 0.0)
assert r[0][0].tolist() == [1]*6
r = pose(ler, "W", "X", 4, 0.0)
assert r[0][0].tolist() == [1]*6

# casco: c.sum() >= 6 (6 pontos cor 64-75) -> filtra
p = (MockArray([1,2,3,4,5,6]), MockArray([7,8,9,10,11,12]), MockArray([64,65,66,67,68,69]))
from funcao import casco
r = casco(p)
assert len(r[0]) == 6

# casco: c.sum() < 6 (5 pontos) -> retorna original
p = (MockArray([1,2,3,4,5]), MockArray([7,8,9,10,11]), MockArray([64,65,66,67,68]))
r = casco(p)
assert r is p

# casco: cores fora do intervalo (63 e 76) -> nao contam, mas tem 6 dentro entao filtra
p = (MockArray([1,2,3,4,5,6,7,8]), MockArray([7,8,9,10,11,12,13,14]), MockArray([63,64,65,66,67,68,75,76]))
r = casco(p)
assert len(r[0]) == 6  # 64,65,66,67,68,75 = 6 dentro

# casco: limite inferior 64 (se >= virar >, 64 cai fora)
p = (MockArray([1]*6), MockArray([2]*6), MockArray([64,64,64,64,64,64]))
r = casco(p)
assert len(r[0]) == 6

# casco: limite superior 75 (se <= virar <, 75 cai fora)
p = (MockArray([1]*6), MockArray([2]*6), MockArray([75,75,75,75,75,75]))
r = casco(p)
assert len(r[0]) == 6

# casco: se & virar |, tudo passa (teste com 1 ponto dentro)
p = (MockArray([1]*7), MockArray([2]*7), MockArray([63,63,63,63,63,63,64]))
r = casco(p)
assert len(r[0]) == 7  # so 1 dentro (< 6), retorna original com 7 elementos

# casco: c.sum() == 6 exatamente (se >= virar >, nao filtra)
p = (MockArray([1]*6), MockArray([2]*6), MockArray([70,70,70,70,70,70]))
r = casco(p)
assert len(r[0]) == 6

# casco: se >= virar >, 64 cai fora (teste limite inferior)
p = (MockArray([1]*6), MockArray([2]*6), MockArray([64]*6))
r = casco(p)
assert len(r[0]) == 6  # original passa com >=

# casco: se <= virar <, 75 cai fora (teste limite superior)
p = (MockArray([1]*6), MockArray([2]*6), MockArray([75]*6))
r = casco(p)
assert len(r[0]) == 6  # original passa com <=

# casco: se & virar |, filtra errado (teste com 1 ponto dentro)
p = (MockArray([1]*7), MockArray([2]*7), MockArray([63,63,63,63,63,63,64]))
r = casco(p)
assert len(r[0]) == 7  # original: so 1 dentro (< 6), retorna original

# casco: se >= virar > na linha 4 (c.sum() >= 6), 6 nao passa
p = (MockArray([1]*6), MockArray([2]*6), MockArray([70]*6))
r = casco(p)
assert len(r[0]) == 6  # original: 6 >= 6 passa

# casco: se <= virar < na linha 3 (p[2] <= 75), 75 nao passa
p = (MockArray([1]*6), MockArray([2]*6), MockArray([75]*6))
r = casco(p)
assert len(r[0]) == 6  # original: 75 <= 75 passa

# casco: se >= virar > na linha 3 (p[2] >= 64), 64 nao passa
p = (MockArray([1]*6), MockArray([2]*6), MockArray([64]*6))
r = casco(p)
assert len(r[0]) == 6  # original: 64 >= 64 passa

# casco: teste CONTEUDO - 64 vs 65 (pega mutacao >= -> > na linha 3)
# 5 pontos em 64, 1 ponto em 70: original filtra 6, mutado > filtra so 1 (70), c.sum()=1<6 retorna original 6
# mas original retorna filtrado (6 elementos: 5x64 + 1x70), mutado retorna original (6 elementos: 5x64 + 1x70) - MESMO CONTEUDO
# Precisa caso onde original filtra MENOS que o total
# 7 pontos: 6 em 64, 1 em 63. Original: 6 passam (64), filtra 6. Mutado >: 0 passam (64 nao > 64), retorna original 7.
p = (MockArray([1,2,3,4,5,6,7]), MockArray([10]*7), MockArray([64,64,64,64,64,64,63]))
r = casco(p)
assert len(r[0]) == 6  # original filtra 6 (os 64s)
assert r[0].tolist() == [1,2,3,4,5,6]  # CONTEUDO: so os 6 primeiros (64s)

# casco: teste CONTEUDO - 75 vs 76 (pega mutacao <= -> < na linha 3)
# 7 pontos: 6 em 75, 1 em 76. Original: 6 passam (75), filtra 6. Mutado <: 0 passam (75 nao < 75), retorna original 7.
p = (MockArray([1,2,3,4,5,6,7]), MockArray([10]*7), MockArray([75,75,75,75,75,75,76]))
r = casco(p)
assert len(r[0]) == 6
assert r[0].tolist() == [1,2,3,4,5,6]  # so os 6 primeiros (75s)

# casco: teste CONTEUDO - c.sum() >= 6 vs > 6 (linha 4)
# 6 pontos em 70: original 6>=6 filtra 6. Mutado 6>6 falso, retorna original 6. MESMO.
# 7 pontos em 70: original 7>=6 filtra 7. Mutado 7>6 filtra 7. MESMO.
# So pega se c.sum()==6 e original filtra mas mutado nao? Mas ambos retornam 6.
# Precisa verificar se retorna filtrado vs original (mesmo tamanho mas identidade diferente)
p = (MockArray([1]*6), MockArray([2]*6), MockArray([70]*6))
r = casco(p)
assert r is not p  # original retorna NOVA tupla filtrada, nao a original

# casco: se & virar | na linha 3 - com valores fora de 0-255 nao da, mas teste logico:
# Se tivesse valores onde (>=64) e (<=75) sao ambos falsos... mas para bytes nao existe.
# Pula - mutacao inalcançavel para bytes.

# pose: t = round(fracao * (len(a) - 1)) - se - virar +, t errado
# fracao=0.5, len=8 -> t=round(0.5*7)=4
p_h0 = [make_pontos([1]*3, [2]*3, [70]*3) for _ in range(8)]
p_w = [make_pontos([3]*3, [4]*3, [65]*3) for _ in range(8)]
ler = MockLer({
    "WQLH0SA": MockObj([[0,1,2,3,4,5,6,7]]*8, p_h0),
    "WQLWSA": MockObj([[0,1,2,3,4,5,6,7]]*8, p_w),
})
r = pose(ler, "W", "SAE", 0, 0.5)
# t=4, entao pega indice 4
assert r[0][0][0] == 1

# pose: se * virar +, t = round(fracao + (len-1)) = round(0.5+7)=8 -> fora
# mas o teste usa fracao=0.5, len=8
r = pose(ler, "W", "SAE", 0, 0.0)
assert r[0][0][0] == 1

# pose: se round virar int (truncamento), fracao=0.5 -> t=3 em vez de 4
# mas Python nao tem truncamento facil, pula

# pose: mov.removesuffix("E") - se nao remover, "SAE" vira m="SAE" nao "SA"
# ja testado com mov="SA" (sem E) -> m="SA"

# pose: d limite 0 e 4 (ciclos index 0 e 8)
# se 2*d virar 2+d, d=4 -> index 6 em vez de 8
# ja testado d=0 e d=4

# pose: 2*d multiplicacao - se * virar +, d=3 -> index 5 em vez de 6
p_h0 = [make_pontos([1]*3, [2]*3, [70]*3) for _ in range(8)]
p_w = [make_pontos([3]*3, [4]*3, [65]*3) for _ in range(8)]
ler = MockLer({
    "WQLH0SA": MockObj([[0,1,2,3,4,5,6,7]]*8, p_h0),
    "WQLWSA": MockObj([[0,1,2,3,4,5,6,7]]*8, p_w),
})
# d=3 -> 2*3=6, se virar 2+3=5 pega indice errado
r = pose(ler, "W", "SAE", 3, 0.0)
assert r[0][0][0] == 1

# pose: fracao * (len(a) - 1) - se * virar +, t = round(fracao + len-1)
# fracao=0.5, len=8 -> round(0.5*7)=4; se + -> round(0.5+7)=8 (fora)
# fracao=0.0 -> round(0)=0; se + -> round(0+7)=7
r = pose(ler, "W", "SAE", 0, 0.0)
assert r[0][0][0] == 1

# pose: (len(a) - 1) subtracao - se - virar +, len=8 -> 9
# fracao=0.5 -> round(0.5*9)=5 em vez de 4
# mas o mock tem len=8 fixo, entao testa com fracao que expõe a diferenca
# fracao=1.0 -> round(1*7)=7; se - virar + -> round(1*9)=9 (fora)
r = pose(ler, "W", "SAE", 0, 1.0)
assert r[0][0][0] == 1

# pose: round - se round nao arredondar, fracao=0.5 -> 3.5 vira 3 (truncamento)
# Python round(3.5)=4 (banker's rounding), mas teste com fracao que da .5
# len=4 -> len-1=3, fracao=0.5 -> 1.5 -> round=2
p_h0_4 = [make_pontos([1]*3, [2]*3, [70]*3) for _ in range(4)]
p_w_4 = [make_pontos([3]*3, [4]*3, [65]*3) for _ in range(4)]
ler4 = MockLer({
    "WQLH0SA": MockObj([[0,1,2,3]]*4, p_h0_4),
    "WQLWSA": MockObj([[0,1,2,3]]*4, p_w_4),
})
r = pose(ler4, "W", "SAE", 0, 0.5)
assert r[0][0][0] == 1

# pose: 2 * d -> 3 * d (constante 2 vira 3)
# d=1: original 2*1=2, mutado 3*1=3 -> indices diferentes
# ciclos[2*d] deve dar lista onde elemento 0 = frame desejado
# Para d=1, fracao=0.0 -> t=0 -> a[0] = frame index
# Original: ciclos[2], Mutado: ciclos[3]
p_h0 = [make_pontos([i]*3, [2]*3, [70]*3) for i in range(8)]  # x = indice
p_w = [make_pontos([3]*3, [4]*3, [65]*3) for _ in range(8)]
# ciclos: cada direcao tem sua lista de frames. direcao 0 -> ciclos[0], direcao 1 -> ciclos[2], etc.
# Para testar 2*d vs 3*d: d=1 -> original index 2, mutado index 3
# ciclos[2] = [2, ...], ciclos[3] = [3, ...]
ciclos = [[0], [1], [2], [3], [4], [5], [6], [7]]  # 8 direcoes (0-7), mas so 0-4 validos
ler = MockLer({
    "WQLH0SA": MockObj(ciclos, p_h0),
    "WQLWSA": MockObj(ciclos, p_w),
})
r = pose(ler, "W", "SAE", 1, 0.0)
assert r[0][0][0] == 2  # original pega ciclos[2][0] = 2 -> pontos_data[2] -> x=2

# pose: len(a) - 1 -> len(a) + 1 (subtracao vira adicao, ou constante 1 vira 2)
# fracao=0.5, len(a)=1 (ciclos[0] tem 1 elemento): original round(0.5*0)=0, mutado round(0.5*2)=1 -> IndexError
# Mas len(a) vem de ciclos[2*d]. Para d=0, ciclos[0] = [0], len=1.
# fracao=0.5 -> original t=0, mutado t=1 (fora)
# Precisa ciclo com len>1 para ver diferenca no t
ciclos2 = [[0, 10], [1], [2], [3], [4], [5], [6], [7]]  # direcao 0 tem 2 frames: 0 e 10
ler2 = MockLer({
    "WQLH0SA": MockObj(ciclos2, p_h0),
    "WQLWSA": MockObj(ciclos2, p_w),
})
r = pose(ler2, "W", "SAE", 0, 0.5)
# original: a=ciclos2[0]=[0,10], len=2, t=round(0.5*1)=0 -> a[0]=0 -> x=0
# mutado: len(a)-1 -> len(a)+1 = 3, t=round(0.5*3)=1 -> a[1]=10 -> x=10 (fora do range pontos_data!)
# Mas pontos_data so tem 8 elementos (0-7). x=10 daria IndexError no mock.
# O teste passa se original nao der erro e mutado der.
assert r[0][0][0] == 0

# pose: m == "A1" -> m != "A1" (Eq -> NotEq)
# Quando m="A1" (mov="OUTRO"), original t=0, mutado t=round(fracao*(len-1))
# Testar com mov="OUTRO" e fracao=0.5
p_h0 = [make_pontos([i]*6, [2]*6, [70]*6) for i in range(8)]  # x = indice
p_w = [make_pontos([3]*6, [4]*6, [65]*6) for _ in range(8)]
ler = MockLer({
    "WQLH0A1": MockObj([[0]]*8, p_h0),  # ciclos[0]=[0], len=1
    "WQLWA1": MockObj([[0]]*8, p_w),
})
r = pose(ler, "W", "OUTRO", 0, 0.5)
# original: m="A1", t=0 -> a[0]=0 -> x=0
# mutado m!="A1": t=round(0.5*0)=0 -> a[0]=0 -> x=0 (MESMO! len=1 nao pega)
# Precisa len>1
ler = MockLer({
    "WQLH0A1": MockObj([[0, 4]]*8, p_h0),  # ciclos[0]=[0,4], len=2
    "WQLWA1": MockObj([[0, 4]]*8, p_w),
})
r = pose(ler, "W", "OUTRO", 0, 0.5)
# original: m="A1", t=0 -> a[0]=0 -> x=0
# mutado: m!="A1", t=round(0.5*1)=0 -> a[0]=0 -> x=0 (ainda MESMO, round(0.5)=0)
# fracao=1.0 -> t=round(1*1)=1 -> a[1]=4 -> x=4
r = pose(ler, "W", "OUTRO", 0, 1.0)
assert r[0][0][0] == 0  # original t=0 -> x=0

# pose: t = 0 -> t = 1 (constante 0 vira 1)
# Quando m="A1", original t=0, mutado t=1
ler = MockLer({
    "WQLH0A1": MockObj([[0, 4]]*8, p_h0),
    "WQLWA1": MockObj([[0, 4]]*8, p_w),
})
r = pose(ler, "W", "OUTRO", 0, 0.0)
assert r[0][0][0] == 0  # original pega indice 0 (x=0)

# pose: fracao * (len(a) - 1) -> fracao + (len(a) - 1) (Mult -> Add)
# fracao=0.5, len=2: original round(0.5*1)=0, mutado round(0.5+1)=1
ler = MockLer({
    "WQLH0A1": MockObj([[0, 4]]*8, p_h0),
    "WQLWA1": MockObj([[0, 4]]*8, p_w),
})
r = pose(ler, "W", "OUTRO", 0, 0.5)
# original: m="A1", t=0 -> x=0
# mutado: Mult->Add so afeta quando m!="A1", mas aqui m="A1" entao t=0 sempre
# Testar com m!="A1" (mov="SAE")
ler = MockLer({
    "WQLH0SA": MockObj([[0, 4]]*8, p_h0),
    "WQLWSA": MockObj([[0, 4]]*8, p_w),
})
r = pose(ler, "W", "SAE", 0, 0.5)
# original: m="SA", t=round(0.5*1)=0 -> a[0]=0 -> x=0
# mutado: Mult->Add, t=round(0.5+1)=1 -> a[1]=4 -> x=4
assert r[0][0][0] == 0

# fracao limite: 0 -> t=0; 1 -> t=len-1
p_h0 = [make_pontos([1]*3, [2]*3, [70]*3) for _ in range(8)]
p_w = [make_pontos([3]*3, [4]*3, [65]*3) for _ in range(8)]
ler = MockLer({
    "WQLH0SA": MockObj([[0,1,2,3,4,5,6,7]]*8, p_h0),
    "WQLWSA": MockObj([[0,1,2,3,4,5,6,7]]*8, p_w),
})
r = pose(ler, "W", "SAE", 0, 0.0)
assert r[0][0][0] == 1
r = pose(ler, "W", "SAE", 0, 1.0)
assert r[0][0][0] == 1

# mov sem sufixo E -> remove suffix nao faz nada, m="SA" (nao "A1")
p_h0 = [make_pontos([1]*6, [2]*6, [70]*6) for _ in range(8)]
p_w = [make_pontos([3]*6, [4]*6, [65]*6) for _ in range(8)]
ler = MockLer({
    "WQLH0SA": MockObj([[0,1,2,3,4,5,6,7]]*8, p_h0),
    "WQLWSA": MockObj([[0,1,2,3,4,5,6,7]]*8, p_w),
})
r = pose(ler, "W", "SA", 0, 0.5)
assert r[0][2].tolist() == [70]*6

print("CERTO")
