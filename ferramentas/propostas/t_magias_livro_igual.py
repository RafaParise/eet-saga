from funcao import igual

# Caso comum: campo "escola" com jogo dentro do livro
assert igual("escola", {1, 2, 3}, 2) is True

# Limite "escola": valor exato no conjunto
assert igual("escola", {5}, 5) is True
# Um a menos (não está no conjunto)
assert igual("escola", {5}, 4) is False
# Um a mais (não está no conjunto)
assert igual("escola", {5}, 6) is False

# Caso comum: campo "escola" com string (jogo dentro do livro)
assert igual("escola", "abc", "b") is True
# Limite string: valor exato
assert igual("escola", "x", "x") is True
# Um a menos (caractere anterior não está)
assert igual("escola", "x", "w") is False
# Um a mais (caractere posterior não está)
assert igual("escola", "x", "y") is False

# Primeiro if: livro é None -> True
assert igual("qualquer", None, 10) is True
# Primeiro if: livro é set() vazio -> True
assert igual("qualquer", set(), 10) is True
# Primeiro if: jogo é None -> True
assert igual("qualquer", {1, 2}, None) is True

# Else: campo diferente de "escola", igualdade exata (números)
assert igual("outro", 10, 10) is True
# Limite número: valor exato
assert igual("outro", 7, 7) is True
# Um a menos
assert igual("outro", 7, 6) is False
# Um a mais
assert igual("outro", 7, 8) is False

# Else: campo diferente de "escola", igualdade exata (strings)
assert igual("outro", "texto", "texto") is True
# Limite string: valor exato
assert igual("outro", "a", "a") is True
# Um a menos (string diferente)
assert igual("outro", "a", "b") is False

# Else: campo diferente de "escola", igualdade exata (listas)
assert igual("outro", [1, 2], [1, 2]) is True
# Lista diferente
assert igual("outro", [1, 2], [1, 3]) is False

print("CERTO")
