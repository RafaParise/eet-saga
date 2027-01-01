from funcao import preco_sugerido

# Caso comum: preco valido, nao magico ou preco >= 100 -> retorna preco direto
assert preco_sugerido(150, True, [100, 200, 300]) == (150, "")
assert preco_sugerido(50, False, [10, 20, 30]) == (50, "")
assert preco_sugerido(100, True, [50, 60, 70]) == (100, "")

# Limite do primeiro if: preco=0 (falsy) cai pra median
assert preco_sugerido(0, True, [10, 20, 30]) != (0, "")
# preco=99 magico=True -> condicao falsa (99 < 100), cai pra median
# median([10,20,30])=20 <= 99, entao retorna (99, "")
assert preco_sugerido(99, True, [10, 20, 30]) == (99, "")
# preco=100 magico=True -> condicao verdadeira (preco nao < 100), retorna direto
assert preco_sugerido(100, True, [10, 20, 30]) == (100, "")
# preco=101 magico=True -> condicao verdadeira, retorna direto
assert preco_sugerido(101, True, [10, 20, 30]) == (101, "")

# magico=False: condicao verdadeira mesmo com preco < 100
assert preco_sugerido(50, False, [10, 20, 30]) == (50, "")
assert preco_sugerido(1, False, [10, 20, 30]) == (1, "")

# vendidos vazio ou com menos de 3 positivos
assert preco_sugerido(0, True, []) == (0, "A MAO")
assert preco_sugerido(0, True, [10, 20]) == (0, "A MAO")
assert preco_sugerido(50, True, [10, 20]) == (50, "")
assert preco_sugerido(50, True, [0, -5, 10]) == (50, "")  # so 1 positivo
assert preco_sugerido(0, True, [0, 0, 0]) == (0, "A MAO")  # zero positivos

# Limite len(v) < 3: 2 positivos cai, 3 positivos passa pro median
assert preco_sugerido(0, True, [10, 20]) == (0, "A MAO")
assert preco_sugerido(0, True, [10, 20, 30]) != (0, "A MAO")  # passa pro median
assert preco_sugerido(0, True, [1, 2, 3]) != (0, "A MAO")  # 3 positivos

# Filtro p > 0: 0 e negativos sao ignorados
assert preco_sugerido(0, True, [0, 1, 2]) == (0, "A MAO")  # so 2 positivos
assert preco_sugerido(0, True, [0, 1, 2, 3]) != (0, "A MAO")  # 3 positivos
assert preco_sugerido(0, True, [-1, -2, 1, 2, 3]) != (0, "A MAO")  # 3 positivos

# Median > preco: devolve median com nota (so chega aqui se preco < 100 e magico)
assert preco_sugerido(50, True, [100, 200, 300]) == (200, "era 50")
# preco=99 magico=True, median=200 > 99
assert preco_sugerido(99, True, [150, 200, 250]) == (200, "era 99")
# median exato no meio com 4 elementos
assert preco_sugerido(50, True, [100, 150, 200, 250]) == (175, "era 50")  # median=(150+200)/2=175

# Median <= preco: devolve preco original
assert preco_sugerido(200, True, [100, 150, 200]) == (200, "")
assert preco_sugerido(200, True, [100, 200, 300]) == (200, "")  # median=200, nao > 200
assert preco_sugerido(250, True, [100, 200, 300]) == (250, "")  # median=200 < 250

# Limite median == preco (nao >)
assert preco_sugerido(200, True, [150, 200, 250]) == (200, "")
# median=preco com 4 elementos
assert preco_sugerido(175, True, [100, 150, 200, 250]) == (175, "")  # median=175

# preco < 100 magico=True mas median <= preco
assert preco_sugerido(99, True, [10, 20, 30]) == (99, "")  # median=20 <= 99
assert preco_sugerido(50, True, [10, 20, 30]) == (50, "")  # median=20 <= 50

print("CERTO")
