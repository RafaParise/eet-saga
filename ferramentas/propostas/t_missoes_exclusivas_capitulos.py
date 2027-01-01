from funcao import capitulos

# Caso comum: um lugar, uma missao, chapter "=" 5
lugares = [(1, [("chapter", ("=", 5, False))], 2, 3, ["a"])]
de = {"a": "missao1"}
assert capitulos(lugares, de) == {"missao1": 5}

# Lista vazia
assert capitulos([], {}) == {}

# diz vazio
lugares = [(1, [("chapter", ("=", 5, False))], 2, 3, [])]
assert capitulos(lugares, {"a": "m"}) == {}

# Missao nao esta em de
lugares = [(1, [("chapter", ("=", 5, False))], 2, 3, ["x"])]
assert capitulos(lugares, {}) == {}

# Multiplos lugares para mesma missao: pega o max
lugares = [
    (1, [("chapter", ("=", 3, False))], 2, 3, ["a"]),
    (2, [("chapter", ("=", 7, False))], 2, 3, ["a"]),
]
de = {"a": "m"}
assert capitulos(lugares, de) == {"m": 7}

# Limite "=": valor exato
lugares = [(1, [("chapter", ("=", 10, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {"m": 10}

# Limite ">": v > n
# maximo=30: v=6..30 servem, max=30, mas 30 < 30 e False -> filtrado
lugares = [(1, [("chapter", (">", 5, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {}
# v=30 serve (30 > 29), max=30 -> filtrado
lugares = [(1, [("chapter", (">", 29, False))], 2, 3, ["a"])]
assert capitulos(lugares, de) == {}
# v=31 > maximo, nenhum serve -> ate=-1 -> filtrado
lugares = [(1, [("chapter", (">", 30, False))], 2, 3, ["a"])]
assert capitulos(lugares, de) == {}

# Limite "<": v < n
# v=4 serve, v=5 nao -> teste fronteira 4/5
lugares = [(1, [("chapter", ("<", 5, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {"m": 4}
# v=0 serve, v=1 nao
lugares = [(1, [("chapter", ("<", 1, False))], 2, 3, ["a"])]
assert capitulos(lugares, de) == {"m": 0}
# nenhum v >= 0 serve
lugares = [(1, [("chapter", ("<", 0, False))], 2, 3, ["a"])]
assert capitulos(lugares, de) == {}

# Negacao (nega=True): inverte o resultado
# "=" com nega -> v != n
# v=0..4,6..30 servem, max=30 -> filtrado (30 < 30 False)
lugares = [(1, [("chapter", ("=", 5, True))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {}
# ">" com nega -> v <= n
# v=0..5 servem, max=5 < 30
lugares = [(1, [("chapter", (">", 5, True))], 2, 3, ["a"])]
assert capitulos(lugares, de) == {"m": 5}
# "<" com nega -> v >= n
# v=5..30 servem, max=30 -> filtrado
lugares = [(1, [("chapter", ("<", 5, True))], 2, 3, ["a"])]
assert capitulos(lugares, de) == {}

# Multiplas condicoes chapter: todas devem servir (all)
# v > 2 E v < 8 -> v=3,4,5,6,7 -> ate=7 < 30
lugares = [(1, [("chapter", (">", 2, False)), ("chapter", ("<", 8, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {"m": 7}

# v > 5 E v < 10 -> v=6,7,8,9 -> ate=9
lugares = [(1, [("chapter", (">", 5, False)), ("chapter", ("<", 10, False))], 2, 3, ["a"])]
assert capitulos(lugares, de) == {"m": 9}

# v >= 5 (nega de <) E v <= 10 (nega de >) -> v=5..10 -> ate=10
lugares = [(1, [("chapter", ("<", 5, True)), ("chapter", (">", 10, True))], 2, 3, ["a"])]
assert capitulos(lugares, de) == {"m": 10}

# Missao que vai ate o fim (v >= maximo) e filtrada
lugares = [(1, [("chapter", (">", 0, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {}

# Missao com ate = -1 (nenhum chapter serve) e filtrada
lugares = [(1, [("chapter", ("<", 0, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {}

# Varios elementos em diz para mesma missao
lugares = [(1, [("chapter", ("=", 5, False))], 2, 3, ["a", "b"])]
de = {"a": "m", "b": "m"}
assert capitulos(lugares, de) == {"m": 5}

# Varios elementos em diz para missoes diferentes
lugares = [(1, [("chapter", ("=", 5, False))], 2, 3, ["a", "b"])]
de = {"a": "m1", "b": "m2"}
assert capitulos(lugares, de) == {"m1": 5, "m2": 5}

# maximo personalizado
lugares = [(1, [("chapter", ("=", 25, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de, maximo=25) == {}  # 25 < 25 False
assert capitulos(lugares, de, maximo=26) == {"m": 25}  # 25 < 26 True

# Testa fronteira de maximo com ">"
# v=25,26,27 servem com maximo=27 -> ate=27 -> filtrado (27 < 27 False)
lugares = [(1, [("chapter", (">", 24, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de, maximo=27) == {}
# v=25,26 servem com maximo=26 -> ate=26 -> filtrado
assert capitulos(lugares, de, maximo=26) == {}

# Testa fronteira de maximo com "<"
# v=0..26 servem -> ate=26 < 27
lugares = [(1, [("chapter", ("<", 27, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de, maximo=27) == {"m": 26}
# v=0..25 servem com maximo=26 -> ate=25 < 26
# mas range e 0..26, v < 27 -> todos servem, max=26, 26 < 26 False -> filtrado
lugares = [(1, [("chapter", ("<", 27, False))], 2, 3, ["a"])]
assert capitulos(lugares, de, maximo=26) == {}
# v < 26 com maximo=26 -> v=0..25 -> ate=25 < 26
lugares = [(1, [("chapter", ("<", 26, False))], 2, 3, ["a"])]
assert capitulos(lugares, de, maximo=26) == {"m": 25}

# Testa nega com fronteira de maximo
# v <= 25 com maximo=26 -> ate=25 < 26
lugares = [(1, [("chapter", (">", 25, True))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de, maximo=26) == {"m": 25}

# Multiplos lugares com condicoes diferentes para missoes diferentes
lugares = [
    (1, [("chapter", ("=", 5, False))], 2, 3, ["a"]),
    (2, [("chapter", ("=", 10, False))], 2, 3, ["b"]),
]
de = {"a": "m1", "b": "m2"}
assert capitulos(lugares, de) == {"m1": 5, "m2": 10}

# Lugar sem condicao chapter -> cs vazio -> all([]) = True -> ate = maximo -> filtrado
lugares = [(1, [("outro", ("=", 5, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {}

# Lugar com condicao chapter e outra condicao -> so chapter conta
lugares = [(1, [("chapter", ("=", 5, False)), ("outro", ("=", 10, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {"m": 5}

# Testa fronteira "=" com maximo
# "=" 29 com maximo=30 -> ate=29 < 30
lugares = [(1, [("chapter", ("=", 29, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {"m": 29}
# "=" 30 com maximo=30 -> ate=30 -> filtrado
lugares = [(1, [("chapter", ("=", 30, False))], 2, 3, ["a"])]
assert capitulos(lugares, de) == {}

# Testa ">" com nega na fronteira do maximo
# v <= 29 com maximo=30 -> ate=29
lugares = [(1, [("chapter", (">", 29, True))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {"m": 29}

# Testa "<" com nega na fronteira do maximo
# v >= 29 com maximo=30 -> v=29,30 -> ate=30 -> filtrado
lugares = [(1, [("chapter", ("<", 29, True))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de) == {}

# Testa ">" com nega: v <= 5, maximo=10 -> ate=5
lugares = [(1, [("chapter", (">", 5, True))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de, maximo=10) == {"m": 5}

# Testa "<" com nega: v >= 5, maximo=10 -> v=5..10 -> ate=10 -> filtrado (10 < 10 False)
lugares = [(1, [("chapter", ("<", 5, True))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de, maximo=10) == {}

# Testa "=" com nega: v != 5, maximo=10 -> v=0..4,6..10 -> ate=10 -> filtrado
lugares = [(1, [("chapter", ("=", 5, True))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de, maximo=10) == {}

# Testa multiplo chapter com nega
# v != 3 E v != 7 -> v=0,1,2,4,5,6,8,9,10 -> ate=10 -> filtrado
lugares = [(1, [("chapter", ("=", 3, True)), ("chapter", ("=", 7, True))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de, maximo=10) == {}

# Testa multiplo chapter misto
# v > 2 E v != 5 -> v=3,4,6,7,8,9,10 -> ate=10 -> filtrado
lugares = [(1, [("chapter", (">", 2, False)), ("chapter", ("=", 5, True))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de, maximo=10) == {}

# Testa multiplo chapter que da resultado valido
# v > 2 E v < 8 -> v=3,4,5,6,7 -> ate=7 < 10
lugares = [(1, [("chapter", (">", 2, False)), ("chapter", ("<", 8, False))], 2, 3, ["a"])]
de = {"a": "m"}
assert capitulos(lugares, de, maximo=10) == {"m": 7}

print("CERTO")
