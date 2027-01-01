from funcao import compara

# Caso comum: igual
a = {"fogo": ([(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 100)}
b = {"fogo": ([(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 100)}
assert compara(a, b) == "igual"

# Caso comum: uso (mesmo efeito, alcance/alvo/area diferente -> [1] diferente)
a = {"fogo": ([(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 100)}
b = {"fogo": ([(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 200)}
assert compara(a, b) == "uso"

# Caso comum: tempo (efeitos diferentes mas mesma forca)
# so_forca usa indices 0,1,2,6,7,11,12
ef1 = [(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)]
ef2 = [(1, 2, 3, 99, 99, 99, 7, 8, 99, 99, 99, 12, 13)]  # indices 0,1,2,6,7,11,12 iguais
a = {"fogo": (ef1, 100)}
b = {"fogo": (ef2, 100)}
assert compara(a, b) == "tempo"

# Caso comum: None (forca diferente)
ef1 = [(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)]
ef2 = [(9, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)]  # indice 0 diferente
a = {"fogo": (ef1, 100)}
b = {"fogo": (ef2, 100)}
assert compara(a, b) is None

# Vazio: sem chaves em comum
a = {"fogo": ([(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 100)}
b = {"gelo": ([(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 100)}
assert compara(a, b) is None

# Vazio: dicionarios vazios
assert compara({}, {}) is None

# Vazio: lista de efeitos vazia (falsy)
a = {"fogo": ([], 100)}
b = {"fogo": ([], 100)}
assert compara(a, b) is None

# Vazio: um com efeitos, outro sem
a = {"fogo": ([(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 100)}
b = {"fogo": ([], 100)}
assert compara(a, b) is None

# Limite: so_forca igual no limite dos indices (0,1,2,6,7,11,12)
ef1 = [(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)]
ef2 = [(0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 0, 0)]
a = {"fogo": (ef1, 100)}
b = {"fogo": (ef2, 100)}
assert compara(a, b) == "tempo"

# Limite: so_forca difere em indice 0 (um a mais)
ef1 = [(5, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)]
ef2 = [(6, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)]
a = {"fogo": (ef1, 100)}
b = {"fogo": (ef2, 100)}
assert compara(a, b) is None

# Limite: so_forca difere em indice 12 (um a mais)
ef1 = [(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)]
ef2 = [(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14)]
a = {"fogo": (ef1, 100)}
b = {"fogo": (ef2, 100)}
assert compara(a, b) is None

# Multiplas chaves: todas iguais -> igual
a = {"fogo": ([(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 100),
     "gelo": ([(2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14)], 200)}
b = {"fogo": ([(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 100),
     "gelo": ([(2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14)], 200)}
assert compara(a, b) == "igual"

# Multiplas chaves: uma uso -> uso
a = {"fogo": ([(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 100),
     "gelo": ([(2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14)], 200)}
b = {"fogo": ([(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 100),
     "gelo": ([(2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14)], 999)}
assert compara(a, b) == "uso"

# Multiplas chaves: uma tempo -> tempo
ef1 = [(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)]
ef2 = [(1, 2, 3, 99, 99, 99, 7, 8, 99, 99, 99, 12, 13)]
a = {"fogo": (ef1, 100), "gelo": (ef1, 200)}
b = {"fogo": (ef2, 100), "gelo": (ef2, 200)}
assert compara(a, b) == "tempo"

# Multiplas chaves: uma None -> None
ef1 = [(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)]
ef2 = [(9, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)]
a = {"fogo": (ef1, 100), "gelo": (ef1, 200)}
b = {"fogo": (ef2, 100), "gelo": (ef2, 200)}
assert compara(a, b) is None

print("CERTO")
