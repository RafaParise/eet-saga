from funcao import separa

# Caso comum: alguns achados com motivo, outros sem
orig = {"espada": {"achados": [["ferro", 10], ["madeira", 5]]}, "escudo": {"achados": [["couro", 3]]}}
ach = [["ferro", 10], ["ouro", 1], ["couro", 3], ["pedra", 7]]
sem, com = separa(ach, orig)
assert sem == [["ouro", 1], ["pedra", 7]]
assert com == [("ferro", 10, "de fábrica: espada"), ("couro", 3, "de fábrica: escudo")]

# Lista vazia de achados
assert separa([], orig) == ([], [])

# Originais vazio
assert separa([["a", 1]], {}) == ([["a", 1]], [])

# Achado vazio (lista vazia dentro de achados) -> tupla vazia
orig2 = {"x": {"achados": [[]]}}
assert separa([[]], orig2) == ([], [("de fábrica: x",)])

# Limite: item aparece em múltiplos originais
orig3 = {"a": {"achados": [[1]]}, "b": {"achados": [[1]]}}
sem3, com3 = separa([[1]], orig3)
assert sem3 == []
assert com3 == [(1, "de fábrica: a, b")]

# Item com tupla como achado (conversão para tuple)
orig4 = {"k": {"achados": [("x", "y")]}}
sem4, com4 = separa([["x", "y"]], orig4)
assert sem4 == []
assert com4 == [("x", "y", "de fábrica: k")]

# Achados com duplicatas: cada ocorrência é tratada
orig5 = {"it": {"achados": [[9]]}}
sem5, com5 = separa([[9], [9]], orig5)
assert sem5 == []
assert com5 == [(9, "de fábrica: it"), (9, "de fábrica: it")]

# Valor exato no limite numérico (0)
orig6 = {"z": {"achados": [[0]]}}
sem6, com6 = separa([[0], [-1], [1]], orig6)
assert sem6 == [[-1], [1]]
assert com6 == [(0, "de fábrica: z")]

# String vazia como nome do original
orig7 = {"": {"achados": [["vazio"]]}}
sem7, com7 = separa([["vazio"]], orig7)
assert sem7 == []
assert com7 == [("vazio", "de fábrica: ")]

print("CERTO")
