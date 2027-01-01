from funcao import gasto

# Caso comum: interpolação entre duas amostras
assert gasto([[0, 10], [10, 20]], 5) == 15

# quando exatamente no primeiro ponto -> None (bisect retorna 0, condição falha)
assert gasto([[0, 10], [10, 20]], 0) is None

# quando exatamente no último ponto
assert gasto([[0, 10], [10, 20]], 10) == 20

# quando antes da primeira amostra
assert gasto([[0, 10], [10, 20]], -1) is None

# quando depois da última amostra
assert gasto([[0, 10], [10, 20]], 11) is None

# lista vazia
assert gasto([], 5) is None

# uma única amostra
assert gasto([[5, 42]], 5) is None

# duas amostras com mesmo tempo (b == a) -> retorna x sem dividir por zero
# quando=0.5 cai entre as duas amostras de tempo 0 e a de tempo 10
assert gasto([[0, 10], [0, 20], [10, 30]], 0.5) == 20.5

# três amostras, quando no meio
assert gasto([[0, 0], [5, 10], [10, 20]], 5) == 10

# limite: quando = a + 1 (um a mais que o primeiro tempo)
assert gasto([[0, 10], [10, 20]], 1) == 11

# limite: quando = b - 1 (um a menos que o segundo tempo)
assert gasto([[0, 10], [10, 20]], 9) == 19

# interpolação com valores negativos
assert gasto([[0, -10], [10, 10]], 5) == 0

# interpolação com valores decimais
assert gasto([[0, 0], [10, 10]], 3) == 3

print("CERTO")
