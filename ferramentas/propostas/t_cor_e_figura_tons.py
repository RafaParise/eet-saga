from funcao import tons

# Caso comum: duas listas com cores e quantidades
a = [([100, 150, 200], 10), ([50, 100, 150], 20)]
b = [([120, 160, 210], 15), ([60, 110, 160], 25)]
assert tons(a, b) == (17.3, "claros")

# Lista vazia em a
assert tons([], b) is None

# Lista vazia em b
assert tons(a, []) is None

# Ambas vazias
assert tons([], []) is None

# Uma cor só em cada
a1 = [([200, 100, 50], 10)]
b1 = [([180, 120, 60], 15)]
assert tons(a1, b1) == (24.5, "escuros")

# Limite exato: quantidade total = 4, 25% = 1.0, q=1.0 pega tudo da primeira
a2 = [([100, 100, 100], 1), ([200, 200, 200], 3)]
b2 = [([110, 110, 110], 1), ([210, 210, 210], 3)]
assert tons(a2, b2) == (15.0, "escuros")

# Um a menos no limite: total=4, 25%=1, primeira cor q=0.9 < 1, pega 0.9 da primeira e 0.1 da segunda
a3 = [([100, 100, 100], 0.9), ([200, 200, 200], 3.1)]
b3 = [([110, 110, 110], 0.9), ([210, 210, 210], 3.1)]
assert tons(a3, b3) == (15.0, "escuros")

# Um a mais no limite: total=4, 25%=1, primeira cor q=1.1 > 1, pega 1.0 da primeira
a4 = [([100, 100, 100], 1.1), ([200, 200, 200], 2.9)]
b4 = [([110, 110, 110], 1.1), ([210, 210, 210], 2.9)]
assert tons(a4, b4) == (15.0, "escuros")

# Testa ordenação claros (sinal=-1, ordena por -red = red decrescente)
# a tem red alto primeiro, b tem red baixo primeiro
a5 = [([200, 50, 50], 10), ([50, 200, 50], 10)]
b5 = [([50, 50, 200], 10), ([200, 50, 50], 10)]
# claros pega o de red mais alto (200), escuros pega o de red mais baixo (50)
assert tons(a5, b5) == (212.1, "escuros")

# Testa ordenação escuros (sinal=1, ordena por red crescente)
a6 = [([50, 200, 50], 10), ([200, 50, 50], 10)]
b6 = [([200, 50, 50], 10), ([50, 200, 50], 10)]
assert tons(a6, b6) == (0.0, "escuros")

# Distância com divisão por 2 no primeiro componente
# diff red=10 -> (10/2)^2 = 25, diff green=10 -> 100, diff blue=10 -> 100, sqrt(225)=15.0
a7 = [([100, 100, 100], 10)]
b7 = [([110, 110, 110], 10)]
assert tons(a7, b7) == (15.0, "escuros")

# Valores zeros
a8 = [([0, 0, 0], 10)]
b8 = [([0, 0, 0], 10)]
assert tons(a8, b8) == (0.0, "escuros")

# Valores máximos 255
a9 = [([255, 255, 255], 10)]
b9 = [([255, 255, 255], 10)]
assert tons(a9, b9) == (0.0, "escuros")

# Diferença só no primeiro componente (red)
a10 = [([100, 100, 100], 10)]
b10 = [([120, 100, 100], 10)]
# diff red=20 -> (20/2)^2 = 100, sqrt(100) = 10.0
assert tons(a10, b10) == (10.0, "escuros")

print("CERTO")
