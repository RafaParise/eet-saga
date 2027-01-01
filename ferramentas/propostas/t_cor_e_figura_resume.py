from funcao import resume

# Vazio e abaixo do limite
assert resume({}) == []
assert resume({(39, 39, 39): 100}) == []

# Limite max >= 40 (r, g, b)
assert len(resume({(40, 0, 0): 100})) == 1
assert len(resume({(0, 40, 0): 100})) == 1
assert len(resume({(0, 0, 40): 100})) == 1

# Limite peso >= 0.01 * tot
# tot=1000, 1%=10. 9 excluído, 10 incluído.
assert len(resume({(100, 100, 100): 991, (200, 200, 200): 9})) == 1
assert len(resume({(100, 100, 100): 990, (200, 200, 200): 10})) == 2

# Agrupamento >> 4
# 47 >> 4 = 2, 48 >> 4 = 3.
assert len(resume({(47, 47, 47): 10, (48, 48, 48): 10})) == 2

# Média e peso
res = resume({(100, 100, 100): 10, (110, 110, 110): 10})
assert len(res) == 1
assert res[0][1] == 1.0
# Média (105, 105, 105) deve dar o mesmo lab
res2 = resume({(105, 105, 105): 20})
assert res[0][0] == res2[0][0]

# tot ignora max < 40
assert len(resume({(39, 39, 39): 1000, (100, 100, 100): 10})) == 1

# Lab limites (x <= 10)
assert resume({(40, 10, 10): 100})[0][0] != resume({(40, 11, 11): 100})[0][0]

print("CERTO")
