from funcao import lugares

# Caso comum: duas componentes separadas
g = [[1, 1, 0], [0, 1, 0], [0, 0, 1]]
de, tam = lugares(g)
assert de == [[1, 1, 0], [0, 1, 0], [0, 0, 2]]
assert tam == {1: 3, 2: 1}

# Lista vazinha (linha vazinha)
g = [[]]
de, tam = lugares(g)
assert de == [[]]
assert tam == {}

# Texto vazio (grade 1x1 nao andavel)
g = [[0]]
de, tam = lugares(g)
assert de == [[0]]
assert tam == {}

# Grade 1x1 andavel
g = [[1]]
de, tam = lugares(g)
assert de == [[1]]
assert tam == {1: 1}

# Limite: x = larg - 1 (borda direita)
g = [[1, 1]]
de, tam = lugares(g)
assert de == [[1, 1]]
assert tam == {1: 2}

# Limite: x = larg (fora, nao entra no for)
g = [[1]]
de, tam = lugares(g)
assert de[0][0] == 1

# Limite: y = alt - 1 (borda inferior)
g = [[1], [1]]
de, tam = lugares(g)
assert de == [[1], [1]]
assert tam == {1: 2}

# Diagonal nao conecta (so 4 direcoes)
g = [[1, 0], [0, 1]]
de, tam = lugares(g)
assert de == [[1, 0], [0, 2]]
assert tam == {1: 1, 2: 1}

# Celula ja visitada pula (de[y0][x0] verdadeiro)
g = [[1, 1], [1, 1]]
de, tam = lugares(g)
assert de == [[1, 1], [1, 1]]
assert tam == {1: 4}

# Anda falso (0) pula
g = [[0, 1], [1, 0]]
de, tam = lugares(g)
assert de == [[0, 1], [2, 0]]
assert tam == {1: 1, 2: 1}

# Grade 3x3 toda andavel
g = [[1]*3 for _ in range(3)]
de, tam = lugares(g)
assert all(v == 1 for row in de for v in row)
assert tam == {1: 9}

# Grade 2x3 com duas componentes horizontais
g = [[1, 0, 1], [1, 0, 1]]
de, tam = lugares(g)
assert de == [[1, 0, 2], [1, 0, 2]]
assert tam == {1: 2, 2: 2}

print("CERTO")
