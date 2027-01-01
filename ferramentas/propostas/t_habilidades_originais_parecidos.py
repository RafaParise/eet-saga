from funcao import parecidos

# Estrutura: c = (c[0], c[1]) onde c[0] é tupla de tuplas, c[1] lista de tuplas com n[2] tupla de tuplas
a = (((1, 2, 3, 4),), [(0, 0, ((5, 6, 7, 8),), 0)])
b = (((1, 2, 3, 4),), [(0, 0, ((5, 6, 7, 8),), 0)])
assert parecidos(a, b) == 1.0

# Diferente
c = (((9, 8, 7, 6),), [(0, 0, ((1, 2, 3, 4),), 0)])
# a: {repr((1,2,3,4)), repr((5,6,7,8))}  c: {repr((9,8,7,6)), repr((1,2,3,4))}  inter=1 uniao=3 -> 1/3
assert abs(parecidos(a, c) - 1/3) < 0.001

# Vazio: c[0] tupla vazia, c[1] lista vazia
assert parecidos(((), []), ((), [])) == 1.0
assert parecidos(((), []), (((1, 2, 3, 4),), [])) == 0.0

# Parcial: uma folha em comum
d = (((1, 2, 3, 4),), [(0, 0, ((9, 9, 9, 9),), 0)])
# a: {repr((1,2,3,4)), repr((5,6,7,8))}  d: {repr((1,2,3,4)), repr((9,9,9,9))}  inter=1 uniao=3 -> 1/3
assert abs(parecidos(a, d) - 1/3) < 0.001

# Mais casos: a tem 2 folhas, e tem 3, 2 em comum
e = (((1, 2, 3, 4),), [(0, 0, ((5, 6, 7, 8),), 0), (0, 0, ((9, 9, 9, 9),), 0)])
# a: {repr((1,2,3,4)), repr((5,6,7,8))}  e: {repr((1,2,3,4)), repr((5,6,7,8)), repr((9,9,9,9))}  inter=2 uniao=3 -> 2/3
assert abs(parecidos(a, e) - 2/3) < 0.001

# Limites: c[0] com 3 elementos na tupla interna
f = (((1, 2, 3),), [(0, 0, ((5, 6, 7),), 0)])
assert parecidos(f, f) == 1.0

# Limites: c[0] com 5 elementos na tupla interna
g = (((1, 2, 3, 4, 5),), [(0, 0, ((5, 6, 7, 8, 9),), 0)])
assert parecidos(g, g) == 1.0

# Limites: n[2] com 3 elementos
h = (((1, 2, 3, 4),), [(0, 0, ((5, 6, 7),), 0)])
assert parecidos(h, h) == 1.0

# Limites: n[2] com 5 elementos
i = (((1, 2, 3, 4),), [(0, 0, ((5, 6, 7, 8, 9),), 0)])
assert parecidos(i, i) == 1.0

# Ramo if False: a não é tupla len 2
assert parecidos("não tupla", a) == 0.0
assert parecidos(a, "não tupla") == 0.0

# Ramo if False: ambos não tuplas len 2, iguais
assert parecidos("texto", "texto") == 1.0

# Ramo if False: ambos não tuplas len 2, diferentes
assert parecidos("texto1", "texto2") == 0.0

# Ramo if False: tupla len 1
assert parecidos((((1, 2, 3, 4),),), a) == 0.0

# Ramo if False: tupla len 3
assert parecidos((((1, 2, 3, 4),), [(0, 0, ((5, 6, 7, 8),), 0)], "extra"), a) == 0.0

print("CERTO")
