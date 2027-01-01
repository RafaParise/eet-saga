from funcao import dado

# Caso comum: 1d6
assert dado(1, [1, 2, 3, 4, 5, 6]) == [
    (1, 0, 17), (2, 17, 33), (3, 33, 50), (4, 50, 67), (5, 67, 83), (6, 83, 100)
]

# Caso comum: 2d6
assert dado(2, [1, 2, 3, 4, 5, 6]) == [
    (2, 0, 3), (3, 3, 8), (4, 8, 17), (5, 17, 28), (6, 28, 42),
    (7, 42, 58), (8, 58, 72), (9, 72, 83), (10, 83, 92), (11, 92, 97), (12, 97, 100)
]

# n=0: soma sempre 0 com 100%
assert dado(0, [1, 2, 3, 4, 5, 6]) == [(0, 0, 100)]

# faces com um só valor: determinístico
assert dado(3, [5]) == [(15, 0, 100)]

# faces com dois valores: 2d2 (moedas)
assert dado(2, [1, 2]) == [(2, 0, 25), (3, 25, 75), (4, 75, 100)]

# Limite do round: quando ate arredonda igual a antes, não emite faixa
# 1d3: 33.33% cada -> round(33.33)=33, round(66.66)=67, round(100)=100
assert dado(1, [1, 2, 3]) == [(1, 0, 33), (2, 33, 67), (3, 67, 100)]

# 1d4: 25% cada -> round(25)=25, round(50)=50, round(75)=75, round(100)=100
assert dado(1, [1, 2, 3, 4]) == [(1, 0, 25), (2, 25, 50), (3, 50, 75), (4, 75, 100)]

# 1d10: 10% cada -> round(10)=10, round(20)=20... round(100)=100
assert dado(1, list(range(1, 11))) == [(i, (i-1)*10, i*10) for i in range(1, 11)]

# 3d6: teste de distribuição mais complexa - somas 3 e 18 têm prob < 0.5% e são omitidas pelo round
r = dado(3, [1, 2, 3, 4, 5, 6])
assert r[0] == (4, 0, 2)   # 3: 1/216 ≈ 0.46% -> round(0.46)=0 não emite; 4: 3/216 ≈ 1.39% -> round(1.85)=2 emite
assert r[-1] == (17, 98, 100)  # 18: 1/216 ≈ 0.46% -> round(99.54)=100 não emite nova faixa; 17: 3/216 -> round(98.15)=98
assert sum(ate - de for _, de, ate in r) == 100  # cobertura total 100%

# faces não ordenadas: a função ordena por soma (sorted)
assert dado(1, [6, 1, 3, 2, 5, 4]) == dado(1, [1, 2, 3, 4, 5, 6])

# n=1, faces com valores negativos e zero
assert dado(1, [-1, 0, 1]) == [(-1, 0, 33), (0, 33, 67), (1, 67, 100)]

# n=1, faces com repetição (faces pode ter duplicatas? função itera sobre faces, então conta duplicatas)
# Se faces=[1,1,2], probabilidade de 1 é 2/3, de 2 é 1/3
r = dado(1, [1, 1, 2])
assert r == [(1, 0, 67), (2, 67, 100)]

# n=2, faces com valores maiores
assert dado(2, [10, 20]) == [(20, 0, 25), (30, 25, 75), (40, 75, 100)]

print("CERTO")
