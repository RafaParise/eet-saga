from funcao import distancia

# Caso comum: duas listas com elementos
a = [((10, 20, 30), 0.5), ((40, 50, 60), 0.5)]
b = [((10, 20, 30), 0.5), ((40, 50, 60), 0.5)]
assert distancia(a, b) == 0.0

# Lista a vazia
assert distancia([], b) is None

# Lista b vazia
assert distancia(a, []) is None

# Ambas vazias
assert distancia([], []) is None

# Um elemento em cada lado, mesma cor
a1 = [((100, 100, 100), 1.0)]
b1 = [((100, 100, 100), 1.0)]
assert distancia(a1, b1) == 0.0

# Um elemento em cada lado, diferença só no claro-escuro (l) - metade do peso
a2 = [((0, 50, 50), 1.0)]
b2 = [((10, 50, 50), 1.0)]
# sqrt(((0-10)/2)^2 + 0 + 0) = sqrt(25) = 5
assert distancia(a2, b2) == 5.0

# Diferença só em u
a3 = [((50, 0, 50), 1.0)]
b3 = [((50, 10, 50), 1.0)]
# sqrt(0 + 10^2 + 0) = 10
assert distancia(a3, b3) == 10.0

# Diferença só em s_
a4 = [((50, 50, 0), 1.0)]
b4 = [((50, 50, 10), 1.0)]
# sqrt(0 + 0 + 10^2) = 10
assert distancia(a4, b4) == 10.0

# Limite: diferença exata 1 em l (metade = 0.5)
a5 = [((0, 0, 0), 1.0)]
b5 = [((1, 0, 0), 1.0)]
# sqrt(((0-1)/2)^2) = sqrt(0.25) = 0.5
assert distancia(a5, b5) == 0.5

# Limite: um a menos em l (diferença 0)
a6 = [((5, 0, 0), 1.0)]
b6 = [((5, 0, 0), 1.0)]
assert distancia(a6, b6) == 0.0

# Limite: um a mais em l (diferença 2, metade = 1)
a7 = [((0, 0, 0), 1.0)]
b7 = [((2, 0, 0), 1.0)]
# sqrt(((0-2)/2)^2) = sqrt(1) = 1
assert distancia(a7, b7) == 1.0

# Pesos diferentes: o peso do lado x é que conta em vai(x, y)
a8 = [((0, 0, 0), 0.25), ((10, 0, 0), 0.75)]
b8 = [((0, 0, 0), 1.0)]
# vai(a8, b8): 0.25*0 + 0.75*5 = 3.75 / 1 = 3.75
# vai(b8, a8): 1.0 * min(0, 5) = 0 / 1 = 0
# media = (3.75 + 0) / 2 = 1.875
assert abs(distancia(a8, b8) - 1.875) < 1e-9

# Três elementos em cada lado
a9 = [((0, 0, 0), 0.33), ((10, 0, 0), 0.33), ((20, 0, 0), 0.34)]
b9 = [((5, 0, 0), 1.0)]
# vai(a9, b9): cada um acha o mais perto (5), distancias: 2.5, 2.5, 7.5
# media ponderada = (0.33*2.5 + 0.33*2.5 + 0.34*7.5) / 1 = 4.2
# vai(b9, a9): 1.0 * min(2.5, 2.5, 7.5) = 2.5
# media = (4.2 + 2.5) / 2 = 3.35
assert abs(distancia(a9, b9) - 3.35) < 1e-9

# Ordem invertida não muda resultado (simetria)
a10 = [((10, 20, 30), 0.5), ((40, 50, 60), 0.5)]
b10 = [((40, 50, 60), 0.5), ((10, 20, 30), 0.5)]
assert distancia(a10, b10) == 0.0

print("CERTO")
