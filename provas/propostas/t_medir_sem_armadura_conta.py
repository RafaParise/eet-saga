from funcao import conta

# Caso comum: nivel 1, tac0 10, vida 100, ca 5, ataques 2, resiste 0, dado 6, vistos [(1,2,5)], alvo 10
# INIMIGO[1] = (19, 1, 4.5) -> t0=19, n=1, d=4.5
# mais = min(1) = 1, fixo = min(5-2) = 3
# dpr = 2 * (6+3) * chance(9, 10) = 18 * 0.95 = 17.1
# rodadas = 100 / (1 * 4.5 * 1 * chance(19, 5)) = 100 / (4.5 * 0.35) = 63.5
assert conta(1, 10, 100, 5, 2, 0, 6, [(1, 2, 5)], 10) == (17.1, 63.5)

# vistos vazio -> ValueError no min()
try:
    conta(1, 10, 100, 5, 2, 0, 6, [], 10)
except ValueError:
    pass
else:
    assert False, "espera ValueError com vistos vazio"

# nivel inexistente -> KeyError
try:
    conta(99, 10, 100, 5, 2, 0, 6, [(1, 2, 5)], 10)
except KeyError:
    pass
else:
    assert False, "espera KeyError com nivel inexistente"

# resiste = 100 -> ZeroDivisionError
try:
    conta(1, 10, 100, 5, 2, 100, 6, [(1, 2, 5)], 10)
except ZeroDivisionError:
    pass
else:
    assert False, "espera ZeroDivisionError com resiste=100"

# chance teto inferior 0.05: tac0 - mais >> alvo
# tac0=50, mais=1 -> 49, alvo=10 -> (21-39)/20 = -0.9 -> 0.05
# dpr = 2 * 9 * 0.05 = 0.9 -> round 0.9
assert conta(1, 50, 100, 5, 2, 0, 6, [(1, 2, 5)], 10)[0] == 0.9

# chance teto superior 0.95: tac0 - mais << alvo
# tac0=-20, mais=1 -> -21, alvo=10 -> (21-(-31))/20 = 2.6 -> 0.95
# dpr = 2 * 9 * 0.95 = 17.1
assert conta(1, -20, 100, 5, 2, 0, 6, [(1, 2, 5)], 10)[0] == 17.1

# limite exato chance 0.05: tac0 - mais - alvo = 20 -> tac0 = 31
# chance(30, 10) = (21-20)/20 = 0.05
assert conta(1, 31, 100, 5, 2, 0, 6, [(1, 2, 5)], 10)[0] == 0.9

# limite exato chance 0.95: tac0 - mais - alvo = -18 -> tac0 = -7
# chance(-8, 10) = (21-(-18))/20 = 1.95 -> 0.95
assert conta(1, -7, 100, 5, 2, 0, 6, [(1, 2, 5)], 10)[0] == 17.1

# um a menos do teto inferior (chance > 0.05): tac0=30, mais=1 -> 29, alvo=10 -> (21-19)/20 = 0.1
# dpr = 2 * 9 * 0.1 = 1.8
assert conta(1, 30, 100, 5, 2, 0, 6, [(1, 2, 5)], 10)[0] == 1.8

# um a mais do teto superior (chance < 0.95): tac0=14, mais=1 -> 13, alvo=10 -> (21-3)/20 = 0.9
# dpr = 2 * 9 * 0.9 = 16.2
assert conta(1, 14, 100, 5, 2, 0, 6, [(1, 2, 5)], 10)[0] == 16.2

# fixo usa g[2] - g[1] (critico dobra: menor e golpe comum)
# vistos = [(5, 1, 10), (2, 3, 8)] -> fixo = min(10-1, 8-3) = min(9, 5) = 5
# mais = min(5, 2) = 2
# dpr = 2 * (6+5) * chance(8, 10) = 22 * 0.95 = 20.9
assert conta(1, 10, 100, 5, 2, 0, 6, [(5, 1, 10), (2, 3, 8)], 10)[0] == 20.9

# mais usa min(g[0])
# vistos = [(3, 1, 5), (1, 2, 8)] -> mais = min(3, 1) = 1
# fixo = min(5-1, 8-2) = min(4, 6) = 4
# dpr = 2 * (6+4) * chance(9, 10) = 20 * 0.95 = 19.0
assert conta(1, 10, 100, 5, 2, 0, 6, [(3, 1, 5), (1, 2, 8)], 10)[0] == 19.0

# resiste negativo -> rodadas menores (divisor maior: 1 - (-50/100) = 1.5)
assert conta(1, 10, 100, 5, 2, -50, 6, [(1, 2, 5)], 10)[1] < 63.5

# vida = 0 -> 0 rodadas
assert conta(1, 10, 0, 5, 2, 0, 6, [(1, 2, 5)], 10)[1] == 0.0

# ataques = 0 -> dpr = 0
assert conta(1, 10, 100, 5, 0, 0, 6, [(1, 2, 5)], 10)[0] == 0.0

# dado = 0 -> dpr = ataques * fixo * chance
assert conta(1, 10, 100, 5, 2, 0, 0, [(1, 2, 5)], 10)[0] == 5.7

print("CERTO")
