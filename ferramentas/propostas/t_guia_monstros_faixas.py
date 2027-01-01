from funcao import faixas

# Caso comum: intervalo e valor isolado
assert faixas([1, 2, 3, 7]) == "1 a 3, 7"

# Lista vazia
assert faixas([]) == ""

# Um único valor
assert faixas([5]) == "5"

# Dois consecutivos (limite inferior do "a")
assert faixas([1, 2]) == "1 a 2"

# Dois não consecutivos
assert faixas([1, 3]) == "1, 3"

# Todos consecutivos
assert faixas([1, 2, 3, 4, 5]) == "1 a 5"

# Com duplicatas (set remove)
assert faixas([1, 2, 2, 3]) == "1 a 3"

# Fora de ordem (sorted resolve)
assert faixas([3, 1, 2]) == "1 a 3"

# Limite: valor exato onde vira intervalo (n == out[-1][1] + 1)
assert faixas([10, 11]) == "10 a 11"

# Limite: um a menos (não vira intervalo)
assert faixas([10, 12]) == "10, 12"

# Limite: um a mais (vira intervalo maior)
assert faixas([10, 11, 12]) == "10 a 12"

# Vários intervalos separados
assert faixas([1, 2, 5, 6, 10]) == "1 a 2, 5 a 6, 10"

# Negativos e zero
assert faixas([-2, -1, 0, 2]) == "-2 a 0, 2"

print("CERTO")
