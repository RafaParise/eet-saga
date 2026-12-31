from funcao import comparar

# Caso comum: alguns iguais, alguns diferentes, alguns só num lado
# Ordem da função: FALTA (sorted), NOVO (sorted), MUDOU (sorted)
assert comparar({"a": 1, "b": 2, "c": 3}, {"a": 1, "b": 99, "d": 4}) == [
    ("FALTA", "c"), ("NOVO", "d"), ("MUDOU", "b")
]

# Ambos vazios
assert comparar({}, {}) == []

# antes vazio, agora com itens -> tudo NOVO
assert comparar({}, {"x": 10, "y": 20}) == [("NOVO", "x"), ("NOVO", "y")]

# agora vazio, antes com itens -> tudo FALTA
assert comparar({"p": 5, "q": 6}, {}) == [("FALTA", "p"), ("FALTA", "q")]

# Limite: valor exato igual (não entra em MUDOU)
assert comparar({"k": 100}, {"k": 100}) == []

# Limite: um a menos no valor (diferente -> MUDOU)
assert comparar({"k": 100}, {"k": 99}) == [("MUDOU", "k")]

# Limite: um a mais no valor (diferente -> MUDOU)
assert comparar({"k": 100}, {"k": 101}) == [("MUDOU", "k")]

# Chaves ordenadas na saída (sorted)
assert comparar({"z": 1, "a": 2}, {"a": 2, "z": 1}) == []

# Múltiplas chaves: FALTA, MUDOU, NOVO misturados
# Ordem da função: FALTA (sorted), NOVO (sorted), MUDOU (sorted)
assert comparar({"a": 1, "b": 2, "c": 3}, {"b": 2, "c": 9, "d": 4}) == [
    ("FALTA", "a"), ("NOVO", "d"), ("MUDOU", "c")
]

# Tipos diferentes de valor (string vs int) -> MUDOU
assert comparar({"k": "100"}, {"k": 100}) == [("MUDOU", "k")]

# None como valor
assert comparar({"k": None}, {"k": None}) == []
assert comparar({"k": None}, {"k": 1}) == [("MUDOU", "k")]

print("CERTO")
