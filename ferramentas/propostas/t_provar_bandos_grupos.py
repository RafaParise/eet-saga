from funcao import grupos

# Caso comum: múltiplos grupos com dificuldade e fichas
# Formato: header, linha ignorada, nomes dos grupos, linhas de dados (1, 2...), difficulty
assert grupos("header\nignored\nA B\n1 x y\n2 p q\ndifficulty 3 4") == {
    "a": (3, ["x", "p"]),
    "b": (4, ["y", "q"]),
}

# Texto vazio -> IndexError (splitlines()[2:] falha)
try:
    grupos("")
    assert False, "esperava IndexError"
except IndexError:
    pass

# Texto só com whitespace -> IndexError
try:
    grupos("   \n  \n")
    assert False, "esperava IndexError"
except IndexError:
    pass

# Duas linhas -> IndexError
try:
    grupos("header\nignored")
    assert False, "esperava IndexError"
except IndexError:
    pass

# Três linhas (names apenas) -> KeyError: 'difficulty'
try:
    grupos("header\nignored\nA B")
    assert False, "esperava KeyError"
except KeyError:
    pass

# Três linhas + difficulty (sem dados) -> listas vazias
assert grupos("header\nignored\nA B\ndifficulty 1 2") == {"a": (1, []), "b": (2, [])}

# Limite: valor exato do "*" para quebrar
assert grupos("h\ni\nG\n1 a\n2 *\ndifficulty 5") == {"g": (5, ["a"])}

# Limite: um a menos que "*" (não quebra)
assert grupos("h\ni\nG\n1 a\n2 b\ndifficulty 5") == {"g": (5, ["a", "b"])}

# Limite: um a mais que "*" (quebra no *)
assert grupos("h\ni\nG\n1 a\n2 *\n3 c\ndifficulty 5") == {"g": (5, ["a"])}

# Linha difficulty com valor exato no índice
assert grupos("h\ni\nX Y\n1 a b\n2 c d\ndifficulty 7 8") == {"x": (7, ["a", "c"]), "y": (8, ["b", "d"])}

# difficulty com valor inválido (não-int) -> ValueError
try:
    grupos("h\ni\nX\n1 a\n2 b\ndifficulty x")
    assert False, "esperava ValueError"
except ValueError:
    pass

# Linha sem "difficulty" -> KeyError
try:
    grupos("h\ni\nX\n1 a\n2 b\nother 5")
    assert False, "esperava KeyError"
except KeyError:
    pass

# Índice k fora do range da linha (linha curta)
assert grupos("h\ni\nX Y\n1 a\ndifficulty 1 2") == {"x": (1, ["a"]), "y": (2, [])}

# Grupo com nome vazio na primeira linha NÃO é possível (split() remove vazios)
# Teste: apenas um grupo
assert grupos("h\ni\nX\n1 a\n2 b\ndifficulty 1 2") == {"x": (1, ["a", "b"])}

# Múltiplos grupos, alguns param no *, outros não
assert grupos("h\ni\nA B C\n1 a b c\n2 * d e\n3 f g h\ndifficulty 1 2 3") == {
    "a": (1, ["a"]),
    "b": (2, ["b", "d", "g"]),
    "c": (3, ["c", "e", "h"]),
}

print("CERTO")
