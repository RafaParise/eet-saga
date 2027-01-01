from funcao import quedas

# Caso comum: queda no meio, cercada por valores bons
assert quedas([(100, 1, 5), (200, 2, 3), (300, 3, 5)], 5) == [(200, 100, 1, [3])]

# Lista vazia
assert quedas([], 5) == []

# Todos valores bons (sem quedas)
assert quedas([(100, 1, 5), (200, 2, 5), (300, 3, 5)], 5) == []

# Todos valores ruins (uma queda até o fim)
assert quedas([(100, 1, 3), (200, 2, 4), (300, 3, 2)], 5) == [(100, 200, 2, [2, 3, 4])]

# Queda no início
assert quedas([(100, 1, 3), (200, 2, 5), (300, 3, 5)], 5) == [(100, 100, 1, [3])]

# Queda no fim
assert quedas([(100, 1, 5), (200, 2, 5), (300, 3, 3)], 5) == [(300, 0, 0, [3])]

# Múltiplas quedas separadas
assert quedas([(100, 1, 5), (200, 2, 3), (300, 3, 5), (400, 4, 2), (500, 5, 5)], 5) == [(200, 100, 1, [3]), (400, 100, 1, [2])]

# Limite exato: v == bom (não entra no if, entra no elif se houver queda ativa)
assert quedas([(100, 1, 5), (200, 2, 5)], 5) == []

# Limite: v == bom - 1 (entra no if)
assert quedas([(100, 1, 5), (200, 2, 4), (300, 3, 5)], 5) == [(200, 100, 1, [4])]

# Limite: v == bom + 1 (entra no if)
assert quedas([(100, 1, 5), (200, 2, 6), (300, 3, 5)], 5) == [(200, 100, 1, [6])]

# Valores repetidos durante a queda (set remove duplicatas)
assert quedas([(100, 1, 5), (200, 2, 3), (300, 3, 3), (400, 4, 5)], 5) == [(200, 200, 2, [3])]

# Queda com duração zero em ms (mesmo timestamp)
assert quedas([(100, 1, 5), (100, 2, 3), (100, 3, 5)], 5) == [(100, 0, 1, [3])]

# Queda com duração zero em quadros (mesmo quadro) - queda começa no 2º elemento
assert quedas([(100, 1, 5), (200, 1, 3), (300, 2, 5)], 5) == [(200, 100, 1, [3])]

print("CERTO")
