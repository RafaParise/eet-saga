from funcao import regra

# Caso comum: op encontrado, modo 1 (troca), modo 2 (porcentagem), modo default (soma)
assert regra("fogo", 100, [("fogo", 50, 1)]) == 50
assert regra("fogo", 100, [("fogo", 50, 2)]) == 50
assert regra("fogo", 100, [("fogo", 50, 3)]) == 150

# Limites do modo: e[2] == 1 (exato), 0 (um a menos -> default), 2 (exato), 3 (um a mais -> default)
assert regra("fogo", 100, [("fogo", 50, 0)]) == 150
assert regra("fogo", 100, [("fogo", 50, 1)]) == 50
assert regra("fogo", 100, [("fogo", 50, 2)]) == 50
assert regra("fogo", 100, [("fogo", 50, 3)]) == 150

# Lista vazia de fontes
assert regra("fogo", 100) == 100

# Fonte vazia dentro de fontes
assert regra("fogo", 100, []) == 100

# Op não encontrado nas fontes
assert regra("fogo", 100, [("agua", 50, 1)]) == 100
assert regra("fogo", 100, [("agua", 50, 2)]) == 100
assert regra("fogo", 100, [("agua", 50, 3)]) == 100

# Múltiplas fontes, múltiplos elementos, ordem de aplicação
assert regra("fogo", 100, [("fogo", 10, 3), ("fogo", 20, 3)]) == 130
assert regra("fogo", 100, [("fogo", 10, 1), ("fogo", 20, 3)]) == 30
assert regra("fogo", 100, [("fogo", 10, 2), ("fogo", 20, 3)]) == 30

# Múltiplas fontes (tuplas separadas)
assert regra("fogo", 100, [("fogo", 10, 3)], [("fogo", 20, 3)]) == 130

# Valor natural zero
assert regra("fogo", 0, [("fogo", 50, 1)]) == 50
assert regra("fogo", 0, [("fogo", 50, 2)]) == 0
assert regra("fogo", 0, [("fogo", 50, 3)]) == 50

# Porcentagem com arredondamento para baixo (// 100)
assert regra("fogo", 100, [("fogo", 150, 2)]) == 150
assert regra("fogo", 100, [("fogo", 99, 2)]) == 99
assert regra("fogo", 100, [("fogo", 101, 2)]) == 101

print("CERTO")
