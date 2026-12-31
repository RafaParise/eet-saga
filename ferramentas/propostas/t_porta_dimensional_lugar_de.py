from funcao import lugar_de

# Caso comum: valor na coordenada exata (r=0)
assert lugar_de([[5]], [0, 0]) == 5

# Lista vazia (de = [])
assert lugar_de([], [0, 0]) == 0

# Linha vazia (de = [[]])
assert lugar_de([[]], [0, 0]) == 0

# Coordenada fora dos limites, folga=0 -> retorna 0 (centro fora, sem busca)
assert lugar_de([[1, 2], [3, 4]], [-1, 0], folga=0) == 0
assert lugar_de([[1, 2], [3, 4]], [0, -1], folga=0) == 0
assert lugar_de([[1, 2], [3, 4]], [2, 0], folga=0) == 0
assert lugar_de([[1, 2], [3, 4]], [0, 2], folga=0) == 0

# Coordenada fora dos limites, folga=3 -> busca expande e acha dentro da grade
assert lugar_de([[1, 2], [3, 4]], [-1, 0], folga=3) == 1
assert lugar_de([[1, 2], [3, 4]], [0, -1], folga=3) == 1
assert lugar_de([[1, 2], [3, 4]], [2, 0], folga=3) == 2
assert lugar_de([[1, 2], [3, 4]], [0, 2], folga=3) == 3

# Valor falsy na coordenada exata, folga=0 -> retorna 0
assert lugar_de([[0]], [0, 0], folga=0) == 0

# Valor truthy na coordenada exata, folga=0
assert lugar_de([[7]], [0, 0], folga=0) == 7

# Valor encontrado no raio 1 (folga=1), não no centro
assert lugar_de([[0, 9], [0, 0]], [0, 0], folga=1) == 9

# Valor encontrado no raio 2 (folga=2), não no raio 1
assert lugar_de([[0, 0, 0], [0, 0, 0], [0, 0, 8]], [0, 0], folga=2) == 8

# Limite exato da folga: valor no canto do quadrado r=folga
assert lugar_de([[0, 0, 1], [0, 0, 0], [0, 0, 0]], [0, 0], folga=2) == 1

# Um a menos que a folga: valor fora do alcance (folga=2 não alcança x=3)
assert lugar_de([[0, 0, 0, 2], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], [0, 0], folga=2) == 0

# Limite exato da folga: valor na borda do quadrado r=folga (x=3, folga=3)
assert lugar_de([[0, 0, 0, 3], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], [0, 0], folga=3) == 3

# Múltiplos truthy: retorna o do menor raio (ordem de varredura)
assert lugar_de([[0, 1], [2, 0]], [0, 0], folga=1) == 1

# Todos falsy dentro da folga
assert lugar_de([[0, 0], [0, 0]], [0, 0], folga=1) == 0

print("CERTO")
