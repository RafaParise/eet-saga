from funcao import defeitos

# Caso comum: uma ficha igual, SPCL a mais, vida max menor
f = {"niveis": 5, "atributos": (10, 12, 14), "vida max": 40, "memo": {"SPCL123": 3}}
outras = [{"niveis": 5, "atributos": (10, 12, 14), "vida max": 42, "memo": {"SPCL123": 1}}]
assert defeitos(f, outras) == ({"SPCL123": 2}, 2)

# Lista vazia -> None
assert defeitos(f, []) is None

# Niveis diferentes -> None
outras_diff_nivel = [{"niveis": 6, "atributos": (10, 12, 14), "vida max": 42, "memo": {"SPCL123": 1}}]
assert defeitos(f, outras_diff_nivel) is None

# Atributos diferentes -> None
outras_diff_attr = [{"niveis": 5, "atributos": (11, 12, 14), "vida max": 42, "memo": {"SPCL123": 1}}]
assert defeitos(f, outras_diff_attr) is None

# Vida max diferença exata no limite (5) -> entra
outras_limite = [{"niveis": 5, "atributos": (10, 12, 14), "vida max": 45, "memo": {"SPCL123": 1}}]
assert defeitos(f, outras_limite) == ({"SPCL123": 2}, 5)

# Vida max diferença um a menos (4) -> entra
outras_menos = [{"niveis": 5, "atributos": (10, 12, 14), "vida max": 44, "memo": {"SPCL123": 1}}]
assert defeitos(f, outras_menos) == ({"SPCL123": 2}, 4)

# Vida max diferença um a mais (6) -> nao entra, None
outras_mais = [{"niveis": 5, "atributos": (10, 12, 14), "vida max": 46, "memo": {"SPCL123": 1}}]
assert defeitos(f, outras_mais) is None

# SPCL com n <= certo -> nao entra em tirar
f2 = {"niveis": 5, "atributos": (10, 12, 14), "vida max": 40, "memo": {"SPCL123": 1}}
outras2 = [{"niveis": 5, "atributos": (10, 12, 14), "vida max": 42, "memo": {"SPCL123": 3}}]
assert defeitos(f2, outras2) == ({}, 2)

# Nao-SPCL com n > certo -> nao entra em tirar
f3 = {"niveis": 5, "atributos": (10, 12, 14), "vida max": 40, "memo": {"MAGIA": 5}}
outras3 = [{"niveis": 5, "atributos": (10, 12, 14), "vida max": 42, "memo": {"MAGIA": 2}}]
assert defeitos(f3, outras3) == ({}, 2)

# Multiplas fichas iguais: certo = min entre elas
f4 = {"niveis": 5, "atributos": (10, 12, 14), "vida max": 40, "memo": {"SPCL123": 5}}
outras4 = [
    {"niveis": 5, "atributos": (10, 12, 14), "vida max": 42, "memo": {"SPCL123": 3}},
    {"niveis": 5, "atributos": (10, 12, 14), "vida max": 44, "memo": {"SPCL123": 1}},
]
assert defeitos(f4, outras4) == ({"SPCL123": 4}, 4)

# Vida max das iguais menor que a de f -> devolve 0 (max com 0)
f5 = {"niveis": 5, "atributos": (10, 12, 14), "vida max": 50, "memo": {"SPCL123": 2}}
outras5 = [{"niveis": 5, "atributos": (10, 12, 14), "vida max": 45, "memo": {"SPCL123": 1}}]
assert defeitos(f5, outras5) == ({"SPCL123": 1}, 0)

# SPCL vazio na ficha -> tirar vazio
f6 = {"niveis": 5, "atributos": (10, 12, 14), "vida max": 40, "memo": {}}
outras6 = [{"niveis": 5, "atributos": (10, 12, 14), "vida max": 42, "memo": {"SPCL123": 1}}]
assert defeitos(f6, outras6) == ({}, 2)

print("CERTO")
