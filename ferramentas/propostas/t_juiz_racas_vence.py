from funcao import vence

# Caso comum: a domina b em algumas chaves
assert vence({"x": 5, "y": 3}, {"x": 3, "y": 2}) == ["x", "y"]

# a domina b em uma chave, empata na outra
assert vence({"x": 5, "y": 3}, {"x": 3, "y": 3}) == ["x"]

# a não domina b (a < b em uma chave)
assert vence({"x": 2, "y": 3}, {"x": 3, "y": 2}) is None

# a == b em todas as chaves -> None
assert vence({"x": 3, "y": 2}, {"x": 3, "y": 2}) is None

# chaves vazias (fora remove tudo) -> None
assert vence({"x": 5}, {"x": 3}, fora=("x",)) is None

# a tem chave extra que b não tem (b.get = 0), a domina
assert vence({"x": 5, "z": 1}, {"x": 3}) == ["x", "z"]

# b tem chave extra que a não tem (a.get = 0), a não domina
assert vence({"x": 5}, {"x": 3, "z": 1}) is None

# Limite: a == b no valor exato
assert vence({"x": 3}, {"x": 3}) is None

# Limite: a um a mais que b
assert vence({"x": 4}, {"x": 3}) == ["x"]

# Limite: a um a menos que b
assert vence({"x": 2}, {"x": 3}) is None

# fora vazio (tupla vazia) - comportamento normal
assert vence({"x": 5}, {"x": 3}, fora=()) == ["x"]

# Múltiplas chaves, fora remove uma
assert vence({"x": 5, "y": 4, "z": 3}, {"x": 3, "y": 2, "z": 1}, fora=("y",)) == ["x", "z"]

# Chaves só em b, a.get = 0 < b.get -> None
assert vence({}, {"x": 1}) is None

# Chaves só em a, a.get > 0 = b.get -> domina
assert vence({"x": 1}, {}) == ["x"]

print("CERTO")
