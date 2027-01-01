from funcao import proximas

# caso comum: area=True (primeiro elemento tem "are") e "de novo" -> retorna so a primeira
assert proximas([[0, ["are", 1, 2, "de novo"]], [1, ["are", 3, 4, "outro"]]], 5) == [[0, ["are", 1, 2, "de novo"]]]

# caso comum: area=True mas nao "de novo" -> filtra por area (elementos com "are")
assert proximas([[0, ["are", 1, 2, "outro"]], [1, ["are", 3, 4, "outro"]], [2, ["outra", 5, 6, "x"]]], 5) == [[0, ["are", 1, 2, "outro"]], [1, ["are", 3, 4, "outro"]]]

# caso comum: area=False (primeiro elemento nao tem "are") -> filtra por nao-area
assert proximas([[0, ["outra", 1, 2, "x"]], [1, ["are", 3, 4, "y"]], [2, ["terceira", 5, 6, "z"]]], 5) == [[0, ["outra", 1, 2, "x"]], [2, ["terceira", 5, 6, "z"]]]

# limite: quantas=0 -> lista vazia
assert proximas([[0, ["are", 1, 2, "outro"]], [1, ["are", 3, 4, "x"]]], 0) == []

# limite: quantas=1 -> so o primeiro que passa no filtro
assert proximas([[0, ["are", 1, 2, "outro"]], [1, ["are", 3, 4, "x"]], [2, ["outra", 5, 6, "y"]]], 1) == [[0, ["are", 1, 2, "outro"]]]

# limite: quantas maior que disponiveis -> retorna todos que passam
assert proximas([[0, ["are", 1, 2, "outro"]], [1, ["outra", 3, 4, "x"]]], 10) == [[0, ["are", 1, 2, "outro"]]]

# lista vazia -> IndexError (acessa abertas[0])
try:
    proximas([], 3)
    assert False, "deveria ter levantado IndexError"
except IndexError:
    pass

# texto vazio no campo area -> area=False, filtra por nao-area
assert proximas([[0, ["", 1, 2, "x"]], [1, ["are", 3, 4, "y"]]], 5) == [[0, ["", 1, 2, "x"]]]

# "de novo" com area=False -> nao entra no if, filtra por nao-area
assert proximas([[0, ["outra", 1, 2, "de novo"]], [1, ["are", 3, 4, "x"]]], 5) == [[0, ["outra", 1, 2, "de novo"]]]

# quantas=1 com area=True e "de novo" -> retorna so a primeira (corte pelo slice [:1])
assert proximas([[0, ["are", 1, 2, "de novo"]], [1, ["are", 3, 4, "x"]]], 1) == [[0, ["are", 1, 2, "de novo"]]]

print("CERTO")
